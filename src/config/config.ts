// Configuration loader and validator

import type {
  ScanConfig,
  CrawlConfig,
  LLMConfig,
  VisionConfig,
  VerificationConfig,
  OutputConfig,
  PartialScanConfig,
} from './types.js';

// Default configuration values
export const DEFAULT_CRAWL_CONFIG: CrawlConfig = {
  maxDepth: 3,
  maxPages: 100,
  timeout: 300000, // 5 minutes in ms
  concurrency: 5,
  respectRobotsTxt: true,
  waitForDynamic: true,
};

export const DEFAULT_LLM_CONFIG: LLMConfig = {
  provider: 'qwen',
  model: 'qwen-turbo',
  apiKey: '',
  maxTokens: 4096,
};

export const DEFAULT_VISION_CONFIG: VisionConfig = {
  enabled: false,
  provider: 'qwen',
  model: 'qwen-vl-plus',
  apiKey: '',
  solveCaptcha: false,
};

export const DEFAULT_VERIFICATION_CONFIG: VerificationConfig = {
  enableXSS: true,
  enableSQLi: true,
  enablePathTraversal: true,
  maxPayloadsPerPoint: 10,
};

export const DEFAULT_OUTPUT_CONFIG: OutputConfig = {
  format: 'json',
  path: './scan-report.json',
  includeScreenshots: false,
};

// Safe limits for configuration values
export const SAFE_LIMITS = {
  maxDepth: { min: 1, max: 10 },
  maxPages: { min: 1, max: 1000 },
  timeout: { min: 10000, max: 3600000 }, // 10s to 1 hour
  concurrency: { min: 1, max: 20 },
  maxPayloadsPerPoint: { min: 1, max: 50 },
  maxTokens: { min: 100, max: 32000 },
};

/**
 * Clamp a value to safe limits
 */
function clamp(value: number, min: number, max: number): number {
  return Math.max(min, Math.min(max, value));
}

/**
 * Apply safe limits to crawl configuration
 */
function applySafeLimits(config: CrawlConfig): CrawlConfig {
  return {
    ...config,
    maxDepth: clamp(config.maxDepth, SAFE_LIMITS.maxDepth.min, SAFE_LIMITS.maxDepth.max),
    maxPages: clamp(config.maxPages, SAFE_LIMITS.maxPages.min, SAFE_LIMITS.maxPages.max),
    timeout: clamp(config.timeout, SAFE_LIMITS.timeout.min, SAFE_LIMITS.timeout.max),
    concurrency: clamp(config.concurrency, SAFE_LIMITS.concurrency.min, SAFE_LIMITS.concurrency.max),
  };
}

/**
 * Merge partial configuration with defaults
 */
export function mergeConfig(partial: PartialScanConfig): ScanConfig {
  const crawlConfig: CrawlConfig = {
    ...DEFAULT_CRAWL_CONFIG,
    ...partial.crawl,
  };

  const llmConfig: LLMConfig = {
    ...DEFAULT_LLM_CONFIG,
    ...partial.llm,
  };

  const visionConfig: VisionConfig = {
    ...DEFAULT_VISION_CONFIG,
    ...partial.vision,
  };

  const verificationConfig: VerificationConfig = {
    ...DEFAULT_VERIFICATION_CONFIG,
    ...partial.verification,
  };

  const outputConfig: OutputConfig = {
    ...DEFAULT_OUTPUT_CONFIG,
    ...partial.output,
  };

  return {
    target: partial.target,
    crawl: applySafeLimits(crawlConfig),
    llm: llmConfig,
    vision: visionConfig,
    verification: verificationConfig,
    output: outputConfig,
  };
}

/**
 * Check if any values were clamped to safe limits
 */
export function checkSafeLimitWarnings(partial: PartialScanConfig): string[] {
  const warnings: string[] = [];

  if (partial.crawl?.maxDepth !== undefined) {
    if (partial.crawl.maxDepth > SAFE_LIMITS.maxDepth.max) {
      warnings.push(`maxDepth clamped from ${partial.crawl.maxDepth} to ${SAFE_LIMITS.maxDepth.max}`);
    }
    if (partial.crawl.maxDepth < SAFE_LIMITS.maxDepth.min) {
      warnings.push(`maxDepth clamped from ${partial.crawl.maxDepth} to ${SAFE_LIMITS.maxDepth.min}`);
    }
  }

  if (partial.crawl?.maxPages !== undefined) {
    if (partial.crawl.maxPages > SAFE_LIMITS.maxPages.max) {
      warnings.push(`maxPages clamped from ${partial.crawl.maxPages} to ${SAFE_LIMITS.maxPages.max}`);
    }
    if (partial.crawl.maxPages < SAFE_LIMITS.maxPages.min) {
      warnings.push(`maxPages clamped from ${partial.crawl.maxPages} to ${SAFE_LIMITS.maxPages.min}`);
    }
  }

  if (partial.crawl?.concurrency !== undefined) {
    if (partial.crawl.concurrency > SAFE_LIMITS.concurrency.max) {
      warnings.push(`concurrency clamped from ${partial.crawl.concurrency} to ${SAFE_LIMITS.concurrency.max}`);
    }
    if (partial.crawl.concurrency < SAFE_LIMITS.concurrency.min) {
      warnings.push(`concurrency clamped from ${partial.crawl.concurrency} to ${SAFE_LIMITS.concurrency.min}`);
    }
  }

  if (partial.crawl?.timeout !== undefined) {
    if (partial.crawl.timeout > SAFE_LIMITS.timeout.max) {
      warnings.push(`timeout clamped from ${partial.crawl.timeout} to ${SAFE_LIMITS.timeout.max}`);
    }
    if (partial.crawl.timeout < SAFE_LIMITS.timeout.min) {
      warnings.push(`timeout clamped from ${partial.crawl.timeout} to ${SAFE_LIMITS.timeout.min}`);
    }
  }

  return warnings;
}

/**
 * Validate configuration and return errors
 */
export function validateConfig(config: ScanConfig): string[] {
  const errors: string[] = [];

  if (!config.target || config.target.trim() === '') {
    errors.push('Target URL is required');
  }

  if (config.llm.apiKey === '' && config.llm.provider !== 'local') {
    errors.push('LLM API key is required for non-local providers');
  }

  if (config.vision.enabled && config.vision.apiKey === '' && config.vision.provider !== 'local') {
    errors.push('Vision API key is required when vision is enabled for non-local providers');
  }

  return errors;
}
