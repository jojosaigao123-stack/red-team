// Web server for vulnerability scanner UI

import { createServer, IncomingMessage, ServerResponse } from 'http';
import { WebSocketServer, WebSocket } from 'ws';
import { readFileSync, existsSync } from 'fs';
import { resolve, extname } from 'path';
import { ScanOrchestrator } from '../core/orchestrator.js';
import { mergeConfig } from '../config/config.js';
import { loadConfigFromEnv, loadEnvFile } from '../config/env.js';
import type { ScanEvent } from '../core/types.js';
import type { PartialScanConfig } from '../config/types.js';

// Load .env on startup
loadEnvFile();

const PORT = process.env.WEB_PORT ? parseInt(process.env.WEB_PORT) : 3001;
const clients = new Set<WebSocket>();

// Active scan state
let activeScan: {
  orchestrator: ScanOrchestrator | null;
  isRunning: boolean;
  target: string;
} = {
  orchestrator: null,
  isRunning: false,
  target: '',
};

// MIME types
const MIME_TYPES: Record<string, string> = {
  '.html': 'text/html',
  '.css': 'text/css',
  '.js': 'application/javascript',
  '.json': 'application/json',
  '.png': 'image/png',
  '.svg': 'image/svg+xml',
};

/**
 * Broadcast message to all connected clients
 */
function broadcast(message: object): void {
  const data = JSON.stringify(message);
  for (const client of clients) {
    if (client.readyState === WebSocket.OPEN) {
      client.send(data);
    }
  }
}

/**
 * Handle HTTP requests
 */
function handleRequest(req: IncomingMessage, res: ServerResponse): void {
  const url = req.url || '/';
  
  // API endpoints
  if (url.startsWith('/api/')) {
    handleAPI(req, res, url);
    return;
  }

  // Serve static files
  let filePath = url === '/' ? '/index.html' : url;
  const fullPath = resolve(process.cwd(), 'src/web/public', filePath.slice(1));
  
  if (!existsSync(fullPath)) {
    res.writeHead(404);
    res.end('Not Found');
    return;
  }

  const ext = extname(fullPath);
  const contentType = MIME_TYPES[ext] || 'application/octet-stream';
  
  try {
    const content = readFileSync(fullPath);
    res.writeHead(200, { 'Content-Type': contentType });
    res.end(content);
  } catch {
    res.writeHead(500);
    res.end('Internal Server Error');
  }
}

/**
 * Handle API requests
 */
function handleAPI(req: IncomingMessage, res: ServerResponse, url: string): void {
  res.setHeader('Content-Type', 'application/json');

  // GET /api/status - Get current scan status
  if (url === '/api/status' && req.method === 'GET') {
    res.writeHead(200);
    res.end(JSON.stringify({
      isRunning: activeScan.isRunning,
      target: activeScan.target,
    }));
    return;
  }

  // POST /api/scan/start - Start a new scan
  if (url === '/api/scan/start' && req.method === 'POST') {
    let body = '';
    req.on('data', chunk => body += chunk);
    req.on('end', () => {
      try {
        const params = JSON.parse(body);
        startScan(params);
        res.writeHead(200);
        res.end(JSON.stringify({ success: true, message: 'Scan started' }));
      } catch (error) {
        res.writeHead(400);
        res.end(JSON.stringify({ success: false, error: (error as Error).message }));
      }
    });
    return;
  }

  // POST /api/scan/stop - Stop current scan
  if (url === '/api/scan/stop' && req.method === 'POST') {
    stopScan();
    res.writeHead(200);
    res.end(JSON.stringify({ success: true, message: 'Scan stopped' }));
    return;
  }

  // GET /api/config - Get default config
  if (url === '/api/config' && req.method === 'GET') {
    const config = loadConfigFromEnv('');
    res.writeHead(200);
    res.end(JSON.stringify({
      crawl: config.crawl,
      llm: { provider: config.llm?.provider, model: config.llm?.model },
      verification: config.verification,
    }));
    return;
  }

  res.writeHead(404);
  res.end(JSON.stringify({ error: 'Not Found' }));
}

/**
 * Start a vulnerability scan
 */
async function startScan(params: {
  target: string;
  maxDepth?: number;
  maxPages?: number;
  concurrency?: number;
  enableXSS?: boolean;
  enableSQLi?: boolean;
  enablePathTraversal?: boolean;
}): Promise<void> {
  if (activeScan.isRunning) {
    throw new Error('A scan is already running');
  }

  if (!params.target) {
    throw new Error('Target URL is required');
  }

  // Build config
  const envConfig = loadConfigFromEnv(params.target);
  const partialConfig: PartialScanConfig = {
    target: params.target,
    crawl: {
      ...envConfig.crawl,
      ...(params.maxDepth !== undefined && { maxDepth: params.maxDepth }),
      ...(params.maxPages !== undefined && { maxPages: params.maxPages }),
      ...(params.concurrency !== undefined && { concurrency: params.concurrency }),
    },
    llm: envConfig.llm,
    vision: envConfig.vision,
    verification: {
      ...envConfig.verification,
      ...(params.enableXSS !== undefined && { enableXSS: params.enableXSS }),
      ...(params.enableSQLi !== undefined && { enableSQLi: params.enableSQLi }),
      ...(params.enablePathTraversal !== undefined && { enablePathTraversal: params.enablePathTraversal }),
    },
    output: envConfig.output,
  };

  const config = mergeConfig(partialConfig);
  
  activeScan.isRunning = true;
  activeScan.target = params.target;
  activeScan.orchestrator = new ScanOrchestrator(config);

  broadcast({
    type: 'scan_started',
    target: params.target,
    config: {
      maxDepth: config.crawl.maxDepth,
      maxPages: config.crawl.maxPages,
      concurrency: config.crawl.concurrency,
    },
    timestamp: new Date().toISOString(),
  });

  // Run scan in background
  runScan().catch(error => {
    broadcast({
      type: 'error',
      message: error.message,
      timestamp: new Date().toISOString(),
    });
  });
}

/**
 * Run the scan and broadcast events
 */
async function runScan(): Promise<void> {
  if (!activeScan.orchestrator) return;

  try {
    for await (const event of activeScan.orchestrator.scan()) {
      if (!activeScan.isRunning) break;
      broadcastEvent(event);
    }
  } finally {
    activeScan.isRunning = false;
    activeScan.orchestrator = null;
  }
}

/**
 * Broadcast scan event to clients
 */
function broadcastEvent(event: ScanEvent): void {
  const timestamp = new Date().toISOString();

  switch (event.type) {
    case 'progress':
      broadcast({
        type: 'progress',
        phase: event.progress.phase,
        pagesCrawled: event.progress.pagesCrawled,
        pagesDiscovered: event.progress.pagesDiscovered,
        vulnerabilitiesFound: event.progress.vulnerabilitiesFound,
        timestamp,
      });
      break;

    case 'page_discovered':
      broadcast({
        type: 'page_discovered',
        url: event.url,
        timestamp,
      });
      break;

    case 'page_crawled':
      broadcast({
        type: 'page_crawled',
        url: event.page.url,
        title: event.page.title,
        linksFound: event.page.links?.length || 0,
        formsFound: event.page.forms?.length || 0,
        timestamp,
      });
      break;

    case 'vulnerability_potential':
      broadcast({
        type: 'vulnerability_potential',
        vulnType: event.vuln.type,
        location: event.vuln.location,
        confidence: event.vuln.confidence,
        timestamp,
      });
      break;

    case 'vulnerability_confirmed':
      broadcast({
        type: 'vulnerability_confirmed',
        vulnType: event.vuln.type,
        severity: event.vuln.severity,
        location: event.vuln.location,
        description: event.vuln.description,
        exploit: event.vuln.exploit || null,
        exploitPayloads: event.vuln.exploitPayloads || [],
        exploitVerified: event.vuln.exploitVerified || false,
        timestamp,
      });
      break;

    case 'error':
      broadcast({
        type: 'error',
        message: event.error.message,
        timestamp,
      });
      break;

    case 'complete':
      broadcast({
        type: 'scan_complete',
        report: {
          target: event.report.metadata.target,
          duration: event.report.metadata.duration,
          pagesScanned: event.report.metadata.pagesScanned,
          totalVulnerabilities: event.report.summary.totalVulnerabilities,
          confirmedVulnerabilities: event.report.summary.confirmedVulnerabilities,
          bySeverity: event.report.summary.bySeverity,
          vulnerabilities: event.report.vulnerabilities.map(v => ({
            ...v,
            exploit: v.exploit || null,
            exploitPayloads: v.exploitPayloads || [],
            exploitVerified: v.exploitVerified || false,
          })),
        },
        timestamp,
      });
      break;
  }
}

/**
 * Stop the current scan
 */
function stopScan(): void {
  activeScan.isRunning = false;
  broadcast({
    type: 'scan_stopped',
    timestamp: new Date().toISOString(),
  });
}

// Create HTTP server
const server = createServer(handleRequest);

// Create WebSocket server
const wss = new WebSocketServer({ server });

wss.on('connection', (ws) => {
  clients.add(ws);
  console.log('Client connected');

  // Send current status
  ws.send(JSON.stringify({
    type: 'connected',
    isRunning: activeScan.isRunning,
    target: activeScan.target,
  }));

  ws.on('close', () => {
    clients.delete(ws);
    console.log('Client disconnected');
  });
});

// Start server
server.listen(PORT, () => {
  console.log(`\n🔍 Web Vulnerability Scanner UI`);
  console.log(`━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━`);
  console.log(`🌐 Open http://localhost:${PORT} in your browser`);
  console.log(`━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n`);
});
