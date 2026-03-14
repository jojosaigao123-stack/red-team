// CLI types

export interface CLIOptions {
  target: string;
  output?: string;
  config?: string;
  depth?: number;
  maxPages?: number;
  timeout?: number;
  concurrency?: number;
  llmProvider?: string;
  llmModel?: string;
  visionModel?: string;
  verbose?: boolean;
}
