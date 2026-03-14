// JSON serialization utilities for all data types

import type { PageAnalysis, VulnerabilityAnalysis } from '../llm/types.js';
import type { ScanReport, ScanMetadata, Vulnerability, Evidence } from '../reporter/types.js';

/**
 * Serialize PageAnalysis to JSON string
 */
export function serializePageAnalysis(analysis: PageAnalysis): string {
  return JSON.stringify(analysis, null, 2);
}

/**
 * Deserialize PageAnalysis from JSON string
 */
export function deserializePageAnalysis(json: string): PageAnalysis {
  const parsed = JSON.parse(json);
  return {
    navigationElements: Array.isArray(parsed.navigationElements) ? parsed.navigationElements : [],
    inputPoints: Array.isArray(parsed.inputPoints) ? parsed.inputPoints : [],
    dynamicAreas: Array.isArray(parsed.dynamicAreas) ? parsed.dynamicAreas : [],
    suggestedActions: Array.isArray(parsed.suggestedActions) ? parsed.suggestedActions : [],
  };
}

/**
 * Serialize VulnerabilityAnalysis to JSON string
 */
export function serializeVulnerabilityAnalysis(analysis: VulnerabilityAnalysis): string {
  return JSON.stringify(analysis, null, 2);
}

/**
 * Deserialize VulnerabilityAnalysis from JSON string
 */
export function deserializeVulnerabilityAnalysis(json: string): VulnerabilityAnalysis {
  const parsed = JSON.parse(json);
  return {
    potentialVulnerabilities: Array.isArray(parsed.potentialVulnerabilities)
      ? parsed.potentialVulnerabilities
      : [],
    riskAssessment: parsed.riskAssessment || { overallRisk: 'low', summary: '' },
  };
}

/**
 * Custom replacer for JSON.stringify to handle Buffer and Date
 */
function jsonReplacer(key: string, value: unknown): unknown {
  if (value instanceof Date) {
    return { __type: 'Date', value: value.toISOString() };
  }
  if (Buffer.isBuffer(value)) {
    return { __type: 'Buffer', value: value.toString('base64') };
  }
  return value;
}

/**
 * Custom reviver for JSON.parse to restore Buffer and Date
 */
function jsonReviver(key: string, value: unknown): unknown {
  if (value && typeof value === 'object' && '__type' in value) {
    const typed = value as { __type: string; value: string };
    if (typed.__type === 'Date') {
      return new Date(typed.value);
    }
    if (typed.__type === 'Buffer') {
      return Buffer.from(typed.value, 'base64');
    }
  }
  return value;
}

/**
 * Serialize ScanReport to JSON string
 */
export function serializeScanReport(report: ScanReport): string {
  return JSON.stringify(report, jsonReplacer, 2);
}

/**
 * Deserialize ScanReport from JSON string
 */
export function deserializeScanReport(json: string): ScanReport {
  const parsed = JSON.parse(json, jsonReviver);

  // Ensure dates are properly restored
  if (parsed.metadata) {
    if (typeof parsed.metadata.startTime === 'string') {
      parsed.metadata.startTime = new Date(parsed.metadata.startTime);
    }
    if (typeof parsed.metadata.endTime === 'string') {
      parsed.metadata.endTime = new Date(parsed.metadata.endTime);
    }
  }

  return {
    metadata: parsed.metadata || createDefaultMetadata(),
    siteMap: Array.isArray(parsed.siteMap) ? parsed.siteMap : [],
    vulnerabilities: Array.isArray(parsed.vulnerabilities) ? parsed.vulnerabilities : [],
    headerIssues: Array.isArray(parsed.headerIssues) ? parsed.headerIssues : [],
    summary: parsed.summary || createDefaultSummary(),
  };
}

/**
 * Create default metadata for missing fields
 */
function createDefaultMetadata(): ScanMetadata {
  return {
    target: '',
    startTime: new Date(),
    endTime: new Date(),
    duration: 0,
    pagesScanned: 0,
    llmModel: '',
    config: {
      target: '',
      crawl: {
        maxDepth: 3,
        maxPages: 100,
        timeout: 300000,
        concurrency: 5,
        respectRobotsTxt: true,
        waitForDynamic: true,
      },
      llm: { provider: 'qwen', model: '', apiKey: '', maxTokens: 4096 },
      vision: { enabled: false, provider: 'qwen', model: '', apiKey: '', solveCaptcha: false },
      verification: { enableXSS: true, enableSQLi: true, enablePathTraversal: true, maxPayloadsPerPoint: 10 },
      output: { format: 'json', path: '', includeScreenshots: false },
    },
  };
}

/**
 * Create default summary for missing fields
 */
function createDefaultSummary() {
  return {
    totalPages: 0,
    totalVulnerabilities: 0,
    confirmedVulnerabilities: 0,
    bySeverity: { critical: 0, high: 0, medium: 0, low: 0, info: 0 },
    byType: {},
  };
}

/**
 * Deep equality check for objects (for testing round-trips)
 */
export function deepEqual(a: unknown, b: unknown): boolean {
  if (a === b) return true;

  if (a instanceof Date && b instanceof Date) {
    return a.getTime() === b.getTime();
  }

  if (Buffer.isBuffer(a) && Buffer.isBuffer(b)) {
    return a.equals(b);
  }

  if (typeof a !== 'object' || typeof b !== 'object' || a === null || b === null) {
    return false;
  }

  const keysA = Object.keys(a as object);
  const keysB = Object.keys(b as object);

  if (keysA.length !== keysB.length) return false;

  for (const key of keysA) {
    if (!keysB.includes(key)) return false;
    if (!deepEqual((a as Record<string, unknown>)[key], (b as Record<string, unknown>)[key])) {
      return false;
    }
  }

  return true;
}
