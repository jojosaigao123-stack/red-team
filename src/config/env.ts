// Environment variable loader for configuration
// Loads configuration from .env file and environment variables

import { readFileSync, existsSync } from 'fs';
import { resolve } from 'path';
import type { PartialScanConfig } from './types.js';

/**
 * Parse .env file content into key-value pairs
 */
export function parseEnvFile(content: string): Record<string, string> {
  const result: Record<string, string> = {};
  const lines = content.split('\n');

  for (const line of lines) {
    const trimmed = line.trim();
    
    // Skip empty lines and comments
    if (!trimmed || trimmed.startsWith('#')) {
      continue;
    }

    // Parse KEY=value
    const eqIndex = trimmed.indexOf('=');
    if (eqIndex === -1) {
      continue;
    }

    const key = trimmed.slice(0, eqIndex).trim();
    let value = trimmed.slice(eqIndex + 1).trim();

    // Remove quotes if present
    if ((value.startsWith('"') && value.endsWith('"')) ||
        (value.startsWith("'") && value.endsWith("'"))) {
      value = value.slice(1, -1);
    }

    result[key] = value;
  }

  return result;
}

/**
 * Load .env file from project root
 */
export function loadEnvFile(envPath?: string): Record<string, string> {
  const filePath = envPath || resolve(process.cwd(), '.env');
  
  if (!existsSync(filePath)) {
    return {};
  }

  try {
    const content = readFileSync(filePath, 'utf-8');
    return parseEnvFile(content);
  } catch {
    return {};
  }
}

/**
 * Get environment variable with fallback
 */
function getEnv(env: Record<string, string>, key: string, fallback?: string): string | undefined {
  return process.env[key] || env[key] || fallback;
}

/**
 * Parse boolean from string
 */
function parseBool(value: string | undefined, defaultValue: boolean): boolean {
  if (value === undefined) return defaultValue;
  return value.toLowerCase() === 'true' || value === '1';
}

/**
 * Parse integer from string
 */
function parseInt(value: string | undefined, defaultValue: number): number {
  if (value === undefined) return defaultValue;
  const parsed = Number.parseInt(value, 10);
  return Number.isNaN(parsed) ? defaultValue : parsed;
}

/**
 * Load configuration from environment variables
 */
export function loadConfigFromEnv(target: string, envPath?: string): PartialScanConfig {
  const env = loadEnvFile(envPath);

  // Merge .env values into process.env (don't override existing)
  for (const [key, value] of Object.entries(env)) {
    if (process.env[key] === undefined) {
      process.env[key] = value;
    }
  }

  const config: PartialScanConfig = {
    target,
    crawl: {
      maxDepth: parseInt(getEnv(env, 'CRAWL_MAX_DEPTH'), 3),
      maxPages: parseInt(getEnv(env, 'CRAWL_MAX_PAGES'), 100),
      timeout: parseInt(getEnv(env, 'CRAWL_TIMEOUT'), 300000),
      concurrency: parseInt(getEnv(env, 'CRAWL_CONCURRENCY'), 5),
      respectRobotsTxt: parseBool(getEnv(env, 'CRAWL_RESPECT_ROBOTS'), true),
      waitForDynamic: parseBool(getEnv(env, 'CRAWL_WAIT_DYNAMIC'), true),
    },
    llm: {
      provider: (getEnv(env, 'LLM_PROVIDER') as 'qwen' | 'openai' | 'local') || 'qwen',
      model: getEnv(env, 'LLM_MODEL') || 'qwen-turbo',
      apiKey: getEnv(env, 'QWEN_API_KEY') || '',
      baseUrl: getEnv(env, 'LLM_BASE_URL'),
      maxTokens: parseInt(getEnv(env, 'LLM_MAX_TOKENS'), 4096),
    },
    vision: {
      enabled: parseBool(getEnv(env, 'VISION_ENABLED'), false),
      provider: (getEnv(env, 'LLM_PROVIDER') as 'qwen' | 'openai' | 'local') || 'qwen',
      model: getEnv(env, 'VISION_MODEL') || 'qwen-vl-plus',
      apiKey: getEnv(env, 'QWEN_API_KEY') || '',
      solveCaptcha: parseBool(getEnv(env, 'VISION_SOLVE_CAPTCHA'), false),
    },
    verification: {
      enableXSS: parseBool(getEnv(env, 'VERIFY_XSS'), true),
      enableSQLi: parseBool(getEnv(env, 'VERIFY_SQLI'), true),
      enablePathTraversal: parseBool(getEnv(env, 'VERIFY_PATH_TRAVERSAL'), true),
      maxPayloadsPerPoint: parseInt(getEnv(env, 'VERIFY_MAX_PAYLOADS'), 10),
    },
    output: {
      format: 'json',
      path: getEnv(env, 'OUTPUT_PATH') || './scan-report.json',
      includeScreenshots: parseBool(getEnv(env, 'OUTPUT_SCREENSHOTS'), false),
    },
  };

  return config;
}

/**
 * Check if API key is configured
 */
export function hasApiKey(): boolean {
  return !!(process.env.QWEN_API_KEY || loadEnvFile().QWEN_API_KEY);
}
