// Report generator module

import type { ScanConfig } from '../config/types.js';
import type { CrawledPage } from '../crawler/types.js';
import type { VulnerabilityAnalysis, VulnerabilityType } from '../llm/types.js';
import type { VerificationResult } from '../verifier/types.js';
import type { HeaderCheckResult } from '../headers/types.js';
import type {
  ScanReport,
  ScanMetadata,
  SiteMapEntry,
  Vulnerability,
  ScanSummary,
  Severity,
} from './types.js';
import { serializeScanReport, deserializeScanReport } from '../utils/serialization.js';

export interface ReportData {
  config: ScanConfig;
  startTime: Date;
  endTime: Date;
  crawledPages: CrawledPage[];
  vulnerabilityAnalyses: Map<string, VulnerabilityAnalysis>;
  verificationResults: VerificationResult[];
  headerIssues: HeaderCheckResult[];
}

// Remediation recommendations by vulnerability type
const REMEDIATION_MAP: Record<VulnerabilityType, string> = {
  xss: 'Implement proper output encoding and Content Security Policy. Use context-aware escaping for user input.',
  sqli: 'Use parameterized queries or prepared statements. Never concatenate user input into SQL queries.',
  path_traversal: 'Validate and sanitize file paths. Use allowlists for permitted files and directories.',
  auth_bypass: 'Implement proper authentication checks. Use secure session management and multi-factor authentication.',
  sensitive_data: 'Encrypt sensitive data at rest and in transit. Implement proper access controls.',
  csrf: 'Implement CSRF tokens for state-changing operations. Use SameSite cookie attribute.',
  header_missing: 'Add the recommended security headers to HTTP responses.',
};

// Severity mapping based on vulnerability type
const SEVERITY_MAP: Record<VulnerabilityType, Severity> = {
  xss: 'high',
  sqli: 'critical',
  path_traversal: 'high',
  auth_bypass: 'critical',
  sensitive_data: 'high',
  csrf: 'medium',
  header_missing: 'low',
};

/**
 * Generate scan report from collected data
 */
export function generateReport(data: ReportData): ScanReport {
  const metadata = buildMetadata(data);
  const siteMap = buildSiteMap(data.crawledPages, data.vulnerabilityAnalyses);
  const vulnerabilities = buildVulnerabilities(data.verificationResults, data.vulnerabilityAnalyses);
  const summary = buildSummary(data.crawledPages, vulnerabilities);

  return {
    metadata,
    siteMap,
    vulnerabilities,
    headerIssues: data.headerIssues,
    summary,
  };
}

/**
 * Build report metadata
 */
function buildMetadata(data: ReportData): ScanMetadata {
  return {
    target: data.config.target,
    startTime: data.startTime,
    endTime: data.endTime,
    duration: data.endTime.getTime() - data.startTime.getTime(),
    pagesScanned: data.crawledPages.length,
    llmModel: data.config.llm.model,
    visionModel: data.config.vision.enabled ? data.config.vision.model : undefined,
    config: data.config,
  };
}

/**
 * Build site map from crawled pages
 */
function buildSiteMap(
  pages: CrawledPage[],
  analyses: Map<string, VulnerabilityAnalysis>
): SiteMapEntry[] {
  return pages.map((page) => ({
    url: page.url,
    depth: page.depth,
    forms: page.forms.length,
    endpoints: page.endpoints.length,
    analysis: undefined, // PageAnalysis would be added here if available
  }));
}

/**
 * Build vulnerability list from verification results
 */
function buildVulnerabilities(
  verificationResults: VerificationResult[],
  analyses: Map<string, VulnerabilityAnalysis>
): Vulnerability[] {
  const vulnerabilities: Vulnerability[] = [];
  let idCounter = 1;

  // Add verified vulnerabilities
  for (const result of verificationResults) {
    const vuln = result.vulnerability;
    const severity = result.confirmed
      ? SEVERITY_MAP[vuln.type]
      : lowerSeverity(SEVERITY_MAP[vuln.type]);

    vulnerabilities.push({
      id: `VULN-${String(idCounter++).padStart(4, '0')}`,
      type: vuln.type,
      severity,
      location: vuln.location,
      description: vuln.reasoning,
      confirmed: result.confirmed,
      evidence: result.evidence,
      remediation: REMEDIATION_MAP[vuln.type],
    });
  }

  // Add potential vulnerabilities from LLM analysis
  for (const [url, analysis] of analyses) {
    for (const potentialVuln of analysis.potentialVulnerabilities) {
      // Skip if already in verified list
      const alreadyVerified = vulnerabilities.some(
        (v) => v.location === potentialVuln.location && v.type === potentialVuln.type
      );
      if (alreadyVerified) continue;

      vulnerabilities.push({
        id: `VULN-${String(idCounter++).padStart(4, '0')}`,
        type: potentialVuln.type,
        severity: lowerSeverity(SEVERITY_MAP[potentialVuln.type]),
        location: potentialVuln.location,
        description: potentialVuln.reasoning,
        confirmed: false,
        remediation: REMEDIATION_MAP[potentialVuln.type],
      });
    }
  }

  // Sort by severity
  const severityOrder: Record<Severity, number> = {
    critical: 0,
    high: 1,
    medium: 2,
    low: 3,
    info: 4,
  };

  vulnerabilities.sort((a, b) => {
    const severityDiff = severityOrder[a.severity] - severityOrder[b.severity];
    if (severityDiff !== 0) return severityDiff;
    return a.confirmed === b.confirmed ? 0 : a.confirmed ? -1 : 1;
  });

  return vulnerabilities;
}

/**
 * Lower severity by one level for unconfirmed vulnerabilities
 */
function lowerSeverity(severity: Severity): Severity {
  switch (severity) {
    case 'critical':
      return 'high';
    case 'high':
      return 'medium';
    case 'medium':
      return 'low';
    case 'low':
      return 'info';
    default:
      return 'info';
  }
}

/**
 * Build summary statistics
 */
function buildSummary(pages: CrawledPage[], vulnerabilities: Vulnerability[]): ScanSummary {
  const bySeverity: Record<Severity, number> = {
    critical: 0,
    high: 0,
    medium: 0,
    low: 0,
    info: 0,
  };

  const byType: Record<string, number> = {};

  for (const vuln of vulnerabilities) {
    bySeverity[vuln.severity]++;
    byType[vuln.type] = (byType[vuln.type] || 0) + 1;
  }

  return {
    totalPages: pages.length,
    totalVulnerabilities: vulnerabilities.length,
    confirmedVulnerabilities: vulnerabilities.filter((v) => v.confirmed).length,
    bySeverity,
    byType,
  };
}

/**
 * Serialize report to JSON
 */
export function serialize(report: ScanReport): string {
  return serializeScanReport(report);
}

/**
 * Deserialize report from JSON
 */
export function deserialize(json: string): ScanReport {
  return deserializeScanReport(json);
}

/**
 * Save report to file
 */
export async function saveReport(report: ScanReport, filePath: string): Promise<void> {
  const fs = await import('fs/promises');
  const json = serialize(report);
  await fs.writeFile(filePath, json, 'utf-8');
}

/**
 * Load report from file
 */
export async function loadReport(filePath: string): Promise<ScanReport> {
  const fs = await import('fs/promises');
  const json = await fs.readFile(filePath, 'utf-8');
  return deserialize(json);
}
