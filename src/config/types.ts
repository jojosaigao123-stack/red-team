// Configuration types for the web vulnerability scanner

export interface ScanConfig {
  target: string;
  crawl: CrawlConfig;
  llm: LLMConfig;
  vision: VisionConfig;
  verification: VerificationConfig;
  output: OutputConfig;
}

export interface CrawlConfig {
  maxDepth: number;
  maxPages: number;
  timeout: number;
  concurrency: number;
  respectRobotsTxt: boolean;
  waitForDynamic: boolean;
}

export interface LLMConfig {
  provider: 'qwen' | 'openai' | 'local';
  model: string;
  apiKey: string;
  baseUrl?: string;
  maxTokens: number;
}

export interface VisionConfig {
  enabled: boolean;
  provider: 'qwen' | 'openai' | 'local';
  model: string;
  apiKey: string;
  solveCaptcha: boolean;
}

export interface VerificationConfig {
  enableXSS: boolean;
  enableSQLi: boolean;
  enablePathTraversal: boolean;
  maxPayloadsPerPoint: number;
}

export interface OutputConfig {
  format: 'json';
  path: string;
  includeScreenshots: boolean;
}

// Partial config for user input
export type PartialScanConfig = {
  target: string;
  crawl?: Partial<CrawlConfig>;
  llm?: Partial<LLMConfig>;
  vision?: Partial<VisionConfig>;
  verification?: Partial<VerificationConfig>;
  output?: Partial<OutputConfig>;
};
