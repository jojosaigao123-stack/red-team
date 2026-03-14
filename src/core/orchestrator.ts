// Scan orchestrator - coordinates the entire scanning workflow

import type { ScanConfig } from '../config/types.js';
import type { CrawledPage } from '../crawler/types.js';
import type { VulnerabilityAnalysis, PotentialVulnerability } from '../llm/types.js';
import type { ScanReport, Vulnerability, HeaderCheckResult } from '../reporter/types.js';
import type { VerificationResult } from '../verifier/types.js';
import type { ScanProgress, ScanEvent } from './types.js';

import { Crawler } from '../crawler/crawler.js';
import { QwenClient } from '../llm/client.js';
import { LLMAnalyzer } from '../llm/analyzer.js';
import { QwenVisionClient } from '../vision/client.js';
import { checkHeaders } from '../headers/checker.js';
import { testReflectedXSS } from '../verifier/xss.js';
import { testSQLInjection } from '../verifier/sqli.js';
import { testPathTraversal } from '../verifier/path-traversal.js';
import { generateReport, ReportData } from '../reporter/reporter.js';

/**
 * Scan orchestrator - manages the complete scanning workflow
 */
export class ScanOrchestrator {
  private config: ScanConfig;
  private crawler: Crawler | null = null;
  private llmClient: QwenClient | null = null;
  private llmAnalyzer: LLMAnalyzer | null = null;
  private visionClient: QwenVisionClient | null = null;
  private stopped: boolean = false;

  private progress: ScanProgress = {
    phase: 'crawling',
    pagesDiscovered: 0,
    pagesCrawled: 0,
    pagesAnalyzed: 0,
    vulnerabilitiesFound: 0,
  };

  constructor(config: ScanConfig) {
    this.config = config;
  }

  /**
   * Run the complete scan workflow
   */
  async *scan(): AsyncGenerator<ScanEvent> {
    this.stopped = false;
    const startTime = new Date();

    // Initialize components
    this.initializeComponents();

    const crawledPages: CrawledPage[] = [];
    const vulnerabilityAnalyses = new Map<string, VulnerabilityAnalysis>();
    const verificationResults: VerificationResult[] = [];
    const headerIssues: HeaderCheckResult[] = [];

    try {
      // Phase 1: Crawling
      this.progress.phase = 'crawling';
      yield { type: 'progress', progress: { ...this.progress } };

      for await (const page of this.crawlPages()) {
        if (this.stopped) break;

        crawledPages.push(page);
        this.progress.pagesCrawled++;
        yield { type: 'page_crawled', page };
        yield { type: 'progress', progress: { ...this.progress } };

        // Check headers for first page
        if (crawledPages.length === 1) {
          const issues = checkHeaders(page.headers);
          headerIssues.push(...issues.filter((i) => !i.present));
        }
      }

      if (this.stopped) return;

      // Phase 2: LLM Analysis
      this.progress.phase = 'analyzing';
      yield { type: 'progress', progress: { ...this.progress } };

      for (const page of crawledPages) {
        if (this.stopped) break;

        const analysis = await this.analyzePage(page);
        if (analysis) {
          vulnerabilityAnalyses.set(page.url, analysis);
          this.progress.pagesAnalyzed++;

          // Emit potential vulnerabilities
          for (const vuln of analysis.potentialVulnerabilities) {
            this.progress.vulnerabilitiesFound++;
            yield { type: 'vulnerability_potential', vuln };
          }
        }

        this.progress.currentUrl = page.url;
        yield { type: 'progress', progress: { ...this.progress } };
      }

      if (this.stopped) return;

      // Phase 3: Verification
      this.progress.phase = 'verifying';
      yield { type: 'progress', progress: { ...this.progress } };

      const potentialVulns = this.collectPotentialVulnerabilities(vulnerabilityAnalyses);
      for (const vuln of potentialVulns) {
        if (this.stopped) break;

        const result = await this.verifyVulnerability(vuln, crawledPages);
        if (result) {
          verificationResults.push(result);

          if (result.confirmed) {
            const confirmedVuln = this.toVulnerability(result);
            yield { type: 'vulnerability_confirmed', vuln: confirmedVuln };
          }
        }
      }

      if (this.stopped) return;

      // Phase 4: Report Generation
      this.progress.phase = 'reporting';
      yield { type: 'progress', progress: { ...this.progress } };

      const reportData: ReportData = {
        config: this.config,
        startTime,
        endTime: new Date(),
        crawledPages,
        vulnerabilityAnalyses,
        verificationResults,
        headerIssues,
      };

      const report = generateReport(reportData);

      this.progress.phase = 'complete';
      yield { type: 'progress', progress: { ...this.progress } };
      yield { type: 'complete', report };

    } catch (error) {
      yield { type: 'error', error: error as Error };
    } finally {
      await this.cleanup();
    }
  }

  /**
   * Stop the scan
   */
  async stop(): Promise<void> {
    this.stopped = true;
    if (this.crawler) {
      await this.crawler.stop();
    }
  }

  /**
   * Get current progress
   */
  getProgress(): ScanProgress {
    return { ...this.progress };
  }

  /**
   * Initialize all components
   */
  private initializeComponents(): void {
    // Initialize crawler
    this.crawler = new Crawler(this.config.crawl, {
      onPageDiscovered: () => {
        this.progress.pagesDiscovered++;
      },
    });

    // Initialize LLM client
    if (this.config.llm.apiKey) {
      this.llmClient = new QwenClient(this.config.llm);
      this.llmAnalyzer = new LLMAnalyzer(this.llmClient);
    }

    // Initialize Vision client
    if (this.config.vision.enabled && this.config.vision.apiKey) {
      this.visionClient = new QwenVisionClient(this.config.vision);
    }
  }

  /**
   * Crawl pages
   */
  private async *crawlPages(): AsyncGenerator<CrawledPage> {
    if (!this.crawler) return;

    for await (const page of this.crawler.crawl(this.config.target)) {
      yield page;
    }
  }

  /**
   * Analyze a page with LLM
   */
  private async analyzePage(page: CrawledPage): Promise<VulnerabilityAnalysis | null> {
    if (!this.llmAnalyzer) return null;

    try {
      return await this.llmAnalyzer.analyzeVulnerabilities(page);
    } catch (error) {
      console.error(`Analysis failed for ${page.url}:`, error);
      return null;
    }
  }

  /**
   * Collect all potential vulnerabilities
   */
  private collectPotentialVulnerabilities(
    analyses: Map<string, VulnerabilityAnalysis>
  ): PotentialVulnerability[] {
    const vulns: PotentialVulnerability[] = [];
    for (const analysis of analyses.values()) {
      vulns.push(...analysis.potentialVulnerabilities);
    }
    // Sort by confidence
    return vulns.sort((a, b) => b.confidence - a.confidence);
  }

  /**
   * Verify a potential vulnerability
   */
  private async verifyVulnerability(
    vuln: PotentialVulnerability,
    pages: CrawledPage[]
  ): Promise<VerificationResult | null> {
    const page = pages.find((p) => p.url === vuln.location);
    if (!page) return null;

    // Extract parameter name from selector
    const paramMatch = vuln.selector?.match(/param:(\w+)/);
    const paramName = paramMatch?.[1] || 'q';

    try {
      switch (vuln.type) {
        case 'xss':
          if (this.config.verification.enableXSS) {
            return await testReflectedXSS(vuln.location, paramName, {
              maxPayloads: this.config.verification.maxPayloadsPerPoint,
            });
          }
          break;

        case 'sqli':
          if (this.config.verification.enableSQLi) {
            return await testSQLInjection(vuln.location, paramName, {
              maxPayloads: this.config.verification.maxPayloadsPerPoint,
            });
          }
          break;

        case 'path_traversal':
          if (this.config.verification.enablePathTraversal) {
            return await testPathTraversal(vuln.location, paramName, {
              maxPayloads: this.config.verification.maxPayloadsPerPoint,
            });
          }
          break;
      }
    } catch (error) {
      console.error(`Verification failed for ${vuln.type} at ${vuln.location}:`, error);
    }

    return null;
  }

  /**
   * Convert verification result to vulnerability
   */
  private toVulnerability(result: VerificationResult): Vulnerability {
    return {
      id: `VULN-${Date.now()}`,
      type: result.vulnerability.type,
      severity: 'high',
      location: result.vulnerability.location,
      description: result.vulnerability.reasoning,
      confirmed: result.confirmed,
      evidence: result.evidence,
      remediation: '',
    };
  }

  /**
   * Cleanup resources
   */
  private async cleanup(): Promise<void> {
    if (this.crawler) {
      await this.crawler.stop();
      this.crawler = null;
    }
  }
}

/**
 * Create scan orchestrator
 */
export function createOrchestrator(config: ScanConfig): ScanOrchestrator {
  return new ScanOrchestrator(config);
}
