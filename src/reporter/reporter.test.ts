/**
 * Property-based tests for report generator
 * **Feature: web-vulnerability-scanner, Property 16: Report Content Completeness**
 */

import { describe, it, expect } from 'vitest';
import fc from 'fast-check';
import { generateReport, ReportData } from './reporter.js';
import type { CrawledPage } from '../crawler/types.js';
import type { VulnerabilityAnalysis, VulnerabilityType } from '../llm/types.js';
import type { VerificationResult } from '../verifier/types.js';
import type { Severity } from './types.js';

// Helper to create mock crawled page
function createMockPage(url: string, depth: number): CrawledPage {
  return {
    url,
    depth,
    html: '<html></html>',
    forms: [],
    links: [],
    endpoints: [],
    interactions: [],
    headers: {},
    timestamp: new Date(),
  };
}

// Helper to create mock report data
function createMockReportData(
  pageCount: number,
  vulnCount: number
): ReportData {
  const pages: CrawledPage[] = [];
  for (let i = 0; i < pageCount; i++) {
    pages.push(createMockPage(`https://example.com/page${i}`, Math.floor(i / 3)));
  }

  const verificationResults: VerificationResult[] = [];
  for (let i = 0; i < vulnCount; i++) {
    verificationResults.push({
      vulnerability: {
        type: 'xss' as VulnerabilityType,
        location: `https://example.com/page${i % pageCount}`,
        confidence: 0.8,
        reasoning: `Test vulnerability ${i}`,
      },
      confirmed: i % 2 === 0,
      evidence: i % 2 === 0
        ? { payload: 'test', request: 'GET', response: 'resp', explanation: 'exp' }
        : undefined,
      testedPayloads: [{ payload: 'test', success: i % 2 === 0 }],
    });
  }

  return {
    config: {
      target: 'https://example.com',
      crawl: { maxDepth: 3, maxPages: 100, timeout: 300000, concurrency: 5, respectRobotsTxt: true, waitForDynamic: true },
      llm: { provider: 'qwen', model: 'qwen-turbo', apiKey: 'test', maxTokens: 4096 },
      vision: { enabled: false, provider: 'qwen', model: '', apiKey: '', solveCaptcha: false },
      verification: { enableXSS: true, enableSQLi: true, enablePathTraversal: true, maxPayloadsPerPoint: 10 },
      output: { format: 'json', path: './report.json', includeScreenshots: false },
    },
    startTime: new Date(),
    endTime: new Date(Date.now() + 60000),
    crawledPages: pages,
    vulnerabilityAnalyses: new Map(),
    verificationResults,
    headerIssues: [],
  };
}

describe('Report Generator - Property Tests', () => {
  /**
   * **Feature: web-vulnerability-scanner, Property 16: Report Content Completeness**
   * *For any* scan data, the generated ScanReport SHALL contain:
   * - metadata with all required fields (target, startTime, endTime, duration, pagesScanned, llmModel)
   * - non-empty siteMap array (if pages were crawled)
   * - vulnerabilities array with valid severity values
   * - summary with correct counts
   * **Validates: Requirements 8.1, 8.2, 8.3, 8.4, 8.5, 8.6, 8.7**
   */
  it('Property 16: Report Content Completeness', () => {
    fc.assert(
      fc.property(
        fc.integer({ min: 1, max: 50 }),
        fc.integer({ min: 0, max: 20 }),
        (pageCount, vulnCount) => {
          const data = createMockReportData(pageCount, vulnCount);
          const report = generateReport(data);

          // Metadata completeness
          expect(report.metadata).toBeDefined();
          expect(report.metadata.target).toBeTruthy();
          expect(report.metadata.startTime instanceof Date).toBe(true);
          expect(report.metadata.endTime instanceof Date).toBe(true);
          expect(typeof report.metadata.duration).toBe('number');
          expect(report.metadata.duration).toBeGreaterThanOrEqual(0);
          expect(typeof report.metadata.pagesScanned).toBe('number');
          expect(report.metadata.pagesScanned).toBe(pageCount);
          expect(report.metadata.llmModel).toBeTruthy();

          // SiteMap completeness
          expect(Array.isArray(report.siteMap)).toBe(true);
          expect(report.siteMap.length).toBe(pageCount);

          // Vulnerabilities have valid severity
          const validSeverities: Severity[] = ['critical', 'high', 'medium', 'low', 'info'];
          for (const vuln of report.vulnerabilities) {
            expect(validSeverities).toContain(vuln.severity);
            expect(vuln.id).toBeTruthy();
            expect(vuln.location).toBeTruthy();
            expect(vuln.remediation).toBeTruthy();
          }

          // Summary correctness
          expect(report.summary.totalPages).toBe(pageCount);
          expect(report.summary.totalVulnerabilities).toBe(report.vulnerabilities.length);
          expect(report.summary.confirmedVulnerabilities).toBe(
            report.vulnerabilities.filter((v) => v.confirmed).length
          );

          // Severity counts should sum to total
          const severitySum = Object.values(report.summary.bySeverity).reduce((a, b) => a + b, 0);
          expect(severitySum).toBe(report.summary.totalVulnerabilities);
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 16 extended: Vulnerabilities are sorted by severity
   */
  it('Property 16 extended: Vulnerabilities sorted by severity', () => {
    fc.assert(
      fc.property(
        fc.integer({ min: 5, max: 20 }),
        (vulnCount) => {
          const data = createMockReportData(10, vulnCount);
          const report = generateReport(data);

          const severityOrder: Record<Severity, number> = {
            critical: 0,
            high: 1,
            medium: 2,
            low: 3,
            info: 4,
          };

          // Check sorting
          for (let i = 1; i < report.vulnerabilities.length; i++) {
            const prevSeverity = severityOrder[report.vulnerabilities[i - 1].severity];
            const currSeverity = severityOrder[report.vulnerabilities[i].severity];
            expect(prevSeverity).toBeLessThanOrEqual(currSeverity);
          }
        }
      ),
      { numRuns: 100 }
    );
  });
});

describe('Report Generator - Unit Tests', () => {
  it('should generate report with empty vulnerabilities', () => {
    const data = createMockReportData(5, 0);
    const report = generateReport(data);

    expect(report.vulnerabilities.length).toBe(0);
    expect(report.summary.totalVulnerabilities).toBe(0);
    expect(report.summary.confirmedVulnerabilities).toBe(0);
  });

  it('should calculate duration correctly', () => {
    const data = createMockReportData(1, 0);
    data.startTime = new Date('2024-01-01T10:00:00Z');
    data.endTime = new Date('2024-01-01T10:05:00Z');

    const report = generateReport(data);

    expect(report.metadata.duration).toBe(5 * 60 * 1000); // 5 minutes in ms
  });

  it('should include remediation for all vulnerabilities', () => {
    const data = createMockReportData(5, 10);
    const report = generateReport(data);

    for (const vuln of report.vulnerabilities) {
      expect(vuln.remediation).toBeTruthy();
      expect(vuln.remediation.length).toBeGreaterThan(0);
    }
  });

  it('should generate unique IDs for vulnerabilities', () => {
    const data = createMockReportData(5, 10);
    const report = generateReport(data);

    const ids = report.vulnerabilities.map((v) => v.id);
    const uniqueIds = new Set(ids);
    expect(uniqueIds.size).toBe(ids.length);
  });
});
