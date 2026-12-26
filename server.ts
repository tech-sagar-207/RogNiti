import { spawn, type ChildProcess } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import express, { type NextFunction, type Request, type Response } from 'express';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const PORT = Number(process.env.PORT || 3000);
const FLASK_HOST = '127.0.0.1';
const FLASK_PORT = Number(process.env.FLASK_PORT || 5001);
const FLASK_BASE_URL = `http://${FLASK_HOST}:${FLASK_PORT}`;
const IS_PROD = process.env.NODE_ENV === 'production';

let flaskProcess: ChildProcess | null = null;
let isShuttingDown = false;

// Defense-in-depth sliding-window rate limiter on the Express gateway
const rateBuckets = new Map<string, number[]>();
const RATE_LIMIT_WINDOW_MS = 60_000;
const RATE_LIMIT_MAX_API = 120;

function expressApiRateLimit(req: Request, res: Response, next: NextFunction): void {
  const key = req.ip || req.socket.remoteAddress || 'unknown';
  const now = Date.now();
  const cutoff = now - RATE_LIMIT_WINDOW_MS;
  const timestamps = (rateBuckets.get(key) || []).filter((ts) => ts > cutoff);
  if (timestamps.length >= RATE_LIMIT_MAX_API) {
    res.setHeader('Retry-After', '60');
    res.status(429).json({ error: 'Too many requests. Please wait a moment and try again.' });
    return;
  }
  timestamps.push(now);
  rateBuckets.set(key, timestamps);
  next();
}

// Block direct access to sensitive internal files and backend source paths
const BLOCKED_PATH_PATTERNS = [
  /^\/backend(\/|$)/i,
  /^\/\.env/i,
  /^\/\.git/i,
  /^\/\.venv/i,
  /^\/\.pytest_cache/i,
  /^\/server\.ts$/i,
  /\.(db|db-wal|db-shm|sqlite|sqlite3|py|pyc|joblib|env)$/i,
];

function blockExposedFiles(req: Request, res: Response, next: NextFunction): void {
  const decoded = (() => {
    try {
      return decodeURIComponent(req.path);
    } catch {
      return req.path;
    }
  })();
  if (decoded.includes('..') || BLOCKED_PATH_PATTERNS.some((re) => re.test(decoded))) {
    res.status(404).json({ error: 'Not found.' });
    return;
  }
  next();
}

function applySecurityHeaders(_req: Request, res: Response, next: NextFunction): void {
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.setHeader('Referrer-Policy', 'strict-origin-when-cross-origin');
  res.setHeader('Permissions-Policy', 'camera=(), microphone=(), geolocation=(), payment=()');
  res.setHeader('Cross-Origin-Resource-Policy', 'same-origin');
  if (IS_PROD) {
    res.setHeader('Strict-Transport-Security', 'max-age=31536000; includeSubDomains');
    res.setHeader(
      'Content-Security-Policy',
      "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'"
    );
  }
  next();
}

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
  const pydepsDir = path.resolve(__dirname, 'backend', '.pydeps');

  if (!fs.existsSync(appScript)) {
    console.error('[RogNiti] Flask backend script missing.');
    return;
  }

  const existingPythonPath = process.env.PYTHONPATH || '';
  const pythonPath = fs.existsSync(pydepsDir)
    ? [pydepsDir, existingPythonPath].filter(Boolean).join(path.delimiter)
    : existingPythonPath;

  flaskProcess = spawn(pythonBin, [appScript], {
    cwd: __dirname,
    env: {
      ...process.env,
      PYTHONPATH: pythonPath,
      FLASK_HOST,
      FLASK_PORT: String(FLASK_PORT),
      FLASK_DEBUG: '0',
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
    for (const h of ['content-type', 'accept', 'authorization', 'origin', 'x-forwarded-host']) {
      const val = req.headers[h];
      if (typeof val === 'string') {
        headers[h] = val;
      }
    }
    if (!headers['x-forwarded-host'] && typeof req.headers.host === 'string') {
      headers['x-forwarded-host'] = req.headers.host;
    }
    headers['x-forwarded-for'] = req.ip || req.socket.remoteAddress || '127.0.0.1';

    const hasBody = !['GET', 'HEAD'].includes(req.method.toUpperCase());
    const body = hasBody && req.body !== undefined ? JSON.stringify(req.body) : undefined;
    if (body !== undefined && !headers['content-type']) {
      headers['content-type'] = 'application/json';
    }

    const upstream = await fetch(targetUrl, {
      method: req.method,
      headers,
      body,
      signal: AbortSignal.timeout(20000),
    });

    const contentType = upstream.headers.get('content-type') || 'application/octet-stream';
    const contentDisposition = upstream.headers.get('content-disposition');
    const retryAfter = upstream.headers.get('retry-after');

    res.status(upstream.status);
    res.setHeader('Content-Type', contentType);
    if (contentDisposition) {
      res.setHeader('Content-Disposition', contentDisposition);
    }
    if (retryAfter) {
      res.setHeader('Retry-After', retryAfter);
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
    console.warn('[RogNiti] Flask backend did not become ready within timeout.');
  }

  const app = express();
  app.disable('x-powered-by');
  app.set('trust proxy', 1);
  app.use(blockExposedFiles);
  app.use(applySecurityHeaders);
  app.use(express.json({ limit: '256kb' }));

  app.all('/health', expressApiRateLimit, proxyToFlask);
  app.all('/api/*', expressApiRateLimit, proxyToFlask);

  if (!IS_PROD) {
    const { createServer: createViteServer } = await import('vite');
    const vite = await createViteServer({
      server: { middlewareMode: true },
      appType: 'spa',
    });
    app.use(vite.middlewares);
  } else {
    const distPath = path.resolve(__dirname, 'dist');
    app.use(express.static(distPath, { dotfiles: 'ignore' }));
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
