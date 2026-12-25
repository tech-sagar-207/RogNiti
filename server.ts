import { spawn, type ChildProcess } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import express, { type Request, type Response } from 'express';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const PORT = Number(process.env.PORT || 3000);
const FLASK_HOST = '127.0.0.1';
const FLASK_PORT = Number(process.env.FLASK_PORT || 5001);
const FLASK_BASE_URL = `http://${FLASK_HOST}:${FLASK_PORT}`;
const IS_PROD = process.env.NODE_ENV === 'production';

let flaskProcess: ChildProcess | null = null;
let isShuttingDown = false;

function resolvePythonBin(): string {
  const venvPython = path.resolve(__dirname, '.venv', 'bin', 'python');
  if (fs.existsSync(venvPython)) {
    return venvPython;
  }
  return 'python3';
}

function startFlaskBackend(): void {
  const pythonBin = resolvePythonBin();
  const appScript = path.resolve(__dirname, 'backend', 'app.py');

  if (!fs.existsSync(appScript)) {
    console.error(`[RogNiti] Flask backend script missing at ${appScript}`);
    return;
  }

  flaskProcess = spawn(pythonBin, [appScript], {
    cwd: __dirname,
    env: {
      ...process.env,
      FLASK_HOST,
      FLASK_PORT: String(FLASK_PORT),
      PYTHONUNBUFFERED: '1',
    },
    stdio: ['ignore', 'pipe', 'pipe'],
  });

  flaskProcess.stdout?.on('data', (chunk: Buffer) => {
    process.stdout.write(`[Flask] ${chunk.toString()}`);
  });
  flaskProcess.stderr?.on('data', (chunk: Buffer) => {
    process.stderr.write(`[Flask] ${chunk.toString()}`);
  });

  flaskProcess.on('exit', (code, signal) => {
    if (!isShuttingDown) {
      console.error(`[RogNiti] Flask process exited unexpectedly (code=${code}, signal=${signal}).`);
    }
    flaskProcess = null;
  });
}

async function waitForFlask(timeoutMs = 15000): Promise<boolean> {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    try {
      const res = await fetch(`${FLASK_BASE_URL}/health`, {
        signal: AbortSignal.timeout(1500),
      });
      if (res.status === 200 || res.status === 503) {
        return true;
      }
    } catch {
      // retry until timeout
    }
    await new Promise((resolve) => setTimeout(resolve, 250));
  }
  return false;
}

function shutdown(): void {
  isShuttingDown = true;
  if (flaskProcess && !flaskProcess.killed) {
    flaskProcess.kill('SIGTERM');
  }
}

process.on('SIGINT', () => {
  shutdown();
  process.exit(0);
});
process.on('SIGTERM', () => {
  shutdown();
  process.exit(0);
});
process.on('exit', shutdown);

async function proxyToFlask(req: Request, res: Response): Promise<void> {
  const targetUrl = `${FLASK_BASE_URL}${req.originalUrl}`;
  try {
    const headers: Record<string, string> = {};
    if (typeof req.headers['content-type'] === 'string') {
      headers['Content-Type'] = req.headers['content-type'];
    }
    if (typeof req.headers.accept === 'string') {
      headers.Accept = req.headers.accept;
    }

    const hasBody = !['GET', 'HEAD'].includes(req.method.toUpperCase());
    const body = hasBody && req.body !== undefined ? JSON.stringify(req.body) : undefined;
    if (body !== undefined && !headers['Content-Type']) {
      headers['Content-Type'] = 'application/json';
    }

    const upstream = await fetch(targetUrl, {
      method: req.method,
      headers,
      body,
      signal: AbortSignal.timeout(20000),
    });

    const contentType = upstream.headers.get('content-type') || 'application/octet-stream';
    const contentDisposition = upstream.headers.get('content-disposition');

    res.status(upstream.status);
    res.setHeader('Content-Type', contentType);
    if (contentDisposition) {
      res.setHeader('Content-Disposition', contentDisposition);
    }
    res.setHeader('Cache-Control', 'no-store');
    res.setHeader('X-Content-Type-Options', 'nosniff');

    const arrayBuf = await upstream.arrayBuffer();
    res.send(Buffer.from(arrayBuf));
  } catch (err) {
    const isTimeout = err instanceof Error && err.name === 'TimeoutError';
    res.status(isTimeout ? 504 : 503).json({
      error: isTimeout
        ? 'Assessment service timed out. Please try again.'
        : 'Assessment backend is temporarily unavailable. Please retry in a moment.',
      status: 'service_unavailable',
    });
  }
}

async function main(): Promise<void> {
  startFlaskBackend();
  const flaskReady = await waitForFlask(20000);
  if (flaskReady) {
    console.log(`[RogNiti] Flask ML backend ready on ${FLASK_BASE_URL}`);
  } else {
    console.warn('[RogNiti] Flask backend did not become ready within timeout; continuing with proxy fallback.');
  }

  const app = express();
  app.disable('x-powered-by');
  app.use(express.json({ limit: '256kb' }));

  // Proxy all backend ML, report, health, and history routes directly to Python Flask
  app.all('/health', proxyToFlask);
  app.all('/api/*', proxyToFlask);

  if (!IS_PROD) {
    const { createServer: createViteServer } = await import('vite');
    const vite = await createViteServer({
      server: { middlewareMode: true },
      appType: 'spa',
    });
    app.use(vite.middlewares);
  } else {
    const distPath = path.resolve(__dirname, 'dist');
    app.use(express.static(distPath));
    app.get('*', (_req, res) => {
      res.sendFile(path.resolve(distPath, 'index.html'));
    });
  }

  app.listen(PORT, '0.0.0.0', () => {
    console.log(`[RogNiti] Web server running on http://0.0.0.0:${PORT}`);
  });
}

main().catch((err) => {
  console.error('[RogNiti] Fatal startup error:', err);
  process.exit(1);
});
