#!/usr/bin/env node

// CLI entry point

import { parseArgs, validateOptions, printHelp } from './parser.js';
import type { CLIOptions } from './types.js';
import { mergeConfig, checkSafeLimitWarnings } from '../config/config.js';
import { loadConfigFromEnv, loadEnvFile } from '../config/env.js';
import type { PartialScanConfig } from '../config/types.js';
import { ScanOrchestrator } from '../core/orchestrator.js';
import { saveReport } from '../reporter/reporter.js';
import type { ScanEvent, ScanProgress } from '../core/types.js';

/**
 * Main CLI entry point
 */
async function main(): Promise<void> {
  const args = process.argv.slice(2);

  // Load .env file first
  loadEnvFile();

  // Handle help flag
  if (args.includes('-h') || args.includes('--help') || args.length === 0) {
    printHelp();
    process.exit(0);
  }

  // Parse arguments
  let options: CLIOptions;
  try {
    options = parseArgs(args);
  } catch (error) {
    console.error('Error parsing arguments:', (error as Error).message);
    process.exit(1);
  }

  // Validate options
  const errors = validateOptions(options);
  if (errors.length > 0) {
    console.error('Validation errors:');
    errors.forEach((e) => console.error(`  - ${e}`));
    process.exit(1);
  }

  // Load base config from .env
  const envConfig = loadConfigFromEnv(options.target);

  // Build configuration - CLI options override .env values
  const partialConfig: PartialScanConfig = {
    target: options.target,
    crawl: {
      ...envConfig.crawl,
      ...(options.depth !== undefined && { maxDepth: options.depth }),
      ...(options.maxPages !== undefined && { maxPages: options.maxPages }),
      ...(options.timeout !== undefined && { timeout: options.timeout * 1000 }),
      ...(options.concurrency !== undefined && { concurrency: options.concurrency }),
    },
    llm: {
      ...envConfig.llm,
      ...(options.llmProvider && { provider: options.llmProvider as 'qwen' | 'openai' | 'local' }),
      ...(options.llmModel && { model: options.llmModel }),
    },
    vision: {
      ...envConfig.vision,
      ...(options.visionModel && { enabled: true, model: options.visionModel }),
    },
    output: {
      ...envConfig.output,
      ...(options.output && { path: options.output }),
    },
  };

  // Check for safe limit warnings
  const warnings = checkSafeLimitWarnings(partialConfig);
  if (warnings.length > 0) {
    console.warn('Configuration warnings:');
    warnings.forEach((w) => console.warn(`  - ${w}`));
  }

  // Merge with defaults
  const config = mergeConfig(partialConfig);

  // Print scan info
  console.log('\n🔍 Web Vulnerability Scanner');
  console.log('━'.repeat(50));
  console.log(`Target: ${config.target}`);
  console.log(`Max Depth: ${config.crawl.maxDepth}`);
  console.log(`Max Pages: ${config.crawl.maxPages}`);
  console.log(`LLM Model: ${config.llm.model}`);
  console.log('━'.repeat(50));
  console.log('');

  // Run scan
  const orchestrator = new ScanOrchestrator(config);

  try {
    for await (const event of orchestrator.scan()) {
      handleEvent(event, options.verbose || false);
    }
  } catch (error) {
    console.error('\n❌ Scan failed:', (error as Error).message);
    process.exit(1);
  }
}

/**
 * Handle scan events
 */
function handleEvent(event: ScanEvent, verbose: boolean): void {
  switch (event.type) {
    case 'progress':
      printProgress(event.progress);
      break;

    case 'page_crawled':
      if (verbose) {
        console.log(`  📄 Crawled: ${event.page.url}`);
      }
      break;

    case 'page_discovered':
      if (verbose) {
        console.log(`  🔗 Discovered: ${event.url}`);
      }
      break;

    case 'vulnerability_potential':
      console.log(`  ⚠️  Potential ${event.vuln.type.toUpperCase()}: ${event.vuln.location}`);
      break;

    case 'vulnerability_confirmed':
      console.log(`  🚨 CONFIRMED ${event.vuln.type.toUpperCase()}: ${event.vuln.location}`);
      break;

    case 'error':
      console.error(`  ❌ Error: ${event.error.message}`);
      break;

    case 'complete':
      printSummary(event.report);
      break;
  }
}

/**
 * Print progress
 */
function printProgress(progress: ScanProgress): void {
  const phases: Record<string, string> = {
    crawling: '🕷️  Crawling',
    analyzing: '🔬 Analyzing',
    verifying: '✅ Verifying',
    reporting: '📝 Reporting',
    complete: '✨ Complete',
  };

  process.stdout.write(
    `\r${phases[progress.phase]} | Pages: ${progress.pagesCrawled}/${progress.pagesDiscovered} | Vulns: ${progress.vulnerabilitiesFound}    `
  );
}

/**
 * Print final summary
 */
function printSummary(report: import('../reporter/types.js').ScanReport): void {
  console.log('\n\n');
  console.log('━'.repeat(50));
  console.log('📊 SCAN SUMMARY');
  console.log('━'.repeat(50));
  console.log(`Target: ${report.metadata.target}`);
  console.log(`Duration: ${Math.round(report.metadata.duration / 1000)}s`);
  console.log(`Pages Scanned: ${report.metadata.pagesScanned}`);
  console.log('');
  console.log('Vulnerabilities:');
  console.log(`  🔴 Critical: ${report.summary.bySeverity.critical}`);
  console.log(`  🟠 High: ${report.summary.bySeverity.high}`);
  console.log(`  🟡 Medium: ${report.summary.bySeverity.medium}`);
  console.log(`  🟢 Low: ${report.summary.bySeverity.low}`);
  console.log(`  ⚪ Info: ${report.summary.bySeverity.info}`);
  console.log('');
  console.log(`Total: ${report.summary.totalVulnerabilities} (${report.summary.confirmedVulnerabilities} confirmed)`);
  console.log('━'.repeat(50));

  // Save report
  const outputPath = report.metadata.config.output.path;
  saveReport(report, outputPath)
    .then(() => console.log(`\n📁 Report saved to: ${outputPath}`))
    .catch((err) => console.error(`\n❌ Failed to save report: ${err.message}`));
}

// Run main
main().catch((error) => {
  console.error('Fatal error:', error);
  process.exit(1);
});
