// Reporter types for scan reports

import type { ScanConfig } from '../config/types.js';
import type { PageAnalysis, VulnerabilityType } from '../llm/types.js';

export interface ScanReport {
  metadata: ScanMetadata;
  siteMap: SiteMapEntry[];
  vulnerabilities: Vulnerability[];
  headerIssues: HeaderCheckResult[];
  summary: ScanSummary;
}

export interface ScanMetadata {
  target: string;
  startTime: Date;
  endTime: Date;
  duration: number;
  pagesScanned: number;
  llmModel: string;
  visionModel?: string;
  config: ScanConfig;
}

export interface SiteMapEntry {
  url: string;
  depth: number;
  forms: number;
  endpoints: number;
  analysis?: PageAnalysis;
}

export interface Vulnerability {
  id: string;
  type: VulnerabilityType;
  severity: Severity;
  location: string;
  description: string;
  confirmed: boolean;
  evidence?: Evidence;
  remediation: string;
}

export interface Evidence {
  payload: string;
  request: string;
  response: string;
  screenshot?: Buffer;
  explanation: string;
}

export type Severity = 'critical' | 'high' | 'medium' | 'low' | 'info';

export interface ScanSummary {
  totalPages: number;
  totalVulnerabilities: number;
  confirmedVulnerabilities: number;
  bySeverity: Record<Severity, number>;
  byType: Record<string, number>;
}

export interface HeaderCheckResult {
  header: string;
  present: boolean;
  value?: string;
  recommendation: string;
  severity: Severity;
}

export type SecurityHeader =
  | 'Content-Security-Policy'
  | 'X-Frame-Options'
  | 'X-Content-Type-Options'
  | 'Strict-Transport-Security'
  | 'X-XSS-Protection'
  | 'Referrer-Policy';
