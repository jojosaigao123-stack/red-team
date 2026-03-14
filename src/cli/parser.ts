// CLI argument parser

import { Command } from 'commander';
import type { CLIOptions } from './types.js';

/**
 * Parse command line arguments
 */
export function parseArgs(args: string[]): CLIOptions {
  const program = new Command();

  program
    .name('web-scanner')
    .description('AI-enhanced web vulnerability scanner')
    .version('1.0.0')
    .argument('<target>', 'Target URL to scan')
    .option('-o, --output <path>', 'Output file path', './scan-report.json')
    .option('-c, --config <path>', 'Configuration file path')
    .option('-d, --depth <number>', 'Maximum crawl depth', '3')
    .option('-p, --max-pages <number>', 'Maximum pages to crawl', '100')
    .option('-t, --timeout <number>', 'Scan timeout in seconds', '300')
    .option('--concurrency <number>', 'Concurrent requests', '5')
    .option('--llm-provider <provider>', 'LLM provider (qwen, openai, local)', 'qwen')
    .option('--llm-model <model>', 'LLM model name', 'qwen-turbo')
    .option('--vision-model <model>', 'Vision model name')
    .option('-v, --verbose', 'Verbose output', false);

  program.parse(['node', 'web-scanner', ...args]);

  const opts = program.opts();
  const target = program.args[0];

  return {
    target,
    output: opts.output,
    config: opts.config,
    depth: parseInt(opts.depth, 10),
    maxPages: parseInt(opts.maxPages, 10),
    timeout: parseInt(opts.timeout, 10),
    concurrency: parseInt(opts.concurrency, 10),
    llmProvider: opts.llmProvider,
    llmModel: opts.llmModel,
    visionModel: opts.visionModel,
    verbose: opts.verbose,
  };
}

/**
 * Validate CLI options
 */
export function validateOptions(options: CLIOptions): string[] {
  const errors: string[] = [];

  if (!options.target) {
    errors.push('Target URL is required');
  }

  if (options.depth !== undefined && (options.depth < 1 || options.depth > 10)) {
    errors.push('Depth must be between 1 and 10');
  }

  if (options.maxPages !== undefined && (options.maxPages < 1 || options.maxPages > 1000)) {
    errors.push('Max pages must be between 1 and 1000');
  }

  if (options.timeout !== undefined && (options.timeout < 10 || options.timeout > 3600)) {
    errors.push('Timeout must be between 10 and 3600 seconds');
  }

  if (options.concurrency !== undefined && (options.concurrency < 1 || options.concurrency > 20)) {
    errors.push('Concurrency must be between 1 and 20');
  }

  return errors;
}

/**
 * Print help message
 */
export function printHelp(): void {
  console.log(`
Web Vulnerability Scanner - AI-enhanced security scanning tool

Usage: web-scanner <target> [options]

Arguments:
  target                    Target URL to scan

Options:
  -o, --output <path>       Output file path (default: ./scan-report.json)
  -c, --config <path>       Configuration file path
  -d, --depth <number>      Maximum crawl depth (default: 3)
  -p, --max-pages <number>  Maximum pages to crawl (default: 100)
  -t, --timeout <number>    Scan timeout in seconds (default: 300)
  --concurrency <number>    Concurrent requests (default: 5)
  --llm-provider <provider> LLM provider: qwen, openai, local (default: qwen)
  --llm-model <model>       LLM model name (default: qwen-turbo)
  --vision-model <model>    Vision model name
  -v, --verbose             Verbose output
  -h, --help                Display help
  -V, --version             Display version

Examples:
  web-scanner https://example.com
  web-scanner https://example.com -o report.json -d 5
  web-scanner https://example.com --llm-model qwen-plus -v
`);
}
