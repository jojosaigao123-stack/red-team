// Core orchestrator types

import type { ScanConfig } from '../config/types.js';
import type { CrawledPage } from '../crawler/types.js';
import type { PotentialVulnerability } from '../llm/types.js';
import type { ScanReport, Vulnerability } from '../reporter/types.js';

export interface ScanProgress {
  phase: 'crawling' | 'analyzing' | 'verifying' | 'reporting' | 'complete';
  pagesDiscovered: number;
  pagesCrawled: number;
  pagesAnalyzed: number;
  vulnerabilitiesFound: number;
  currentUrl?: string;
}

export type ScanEvent =
  | { type: 'page_discovered'; url: string }
  | { type: 'page_crawled'; page: CrawledPage }
  | { type: 'vulnerability_potential'; vuln: PotentialVulnerability }
  | { type: 'vulnerability_confirmed'; vuln: Vulnerability }
  | { type: 'progress'; progress: ScanProgress }
  | { type: 'error'; error: Error }
  | { type: 'complete'; report: ScanReport };

export interface IScanOrchestrator {
  scan(config: ScanConfig): AsyncGenerator<ScanEvent>;
  stop(): Promise<void>;
  getProgress(): ScanProgress;
}
