/**
 * Property-based tests for configuration module
 * **Feature: web-vulnerability-scanner, Property 18, 19: Configuration**
 */

import { describe, it, expect } from 'vitest';
import fc from 'fast-check';
import {
  mergeConfig,
  checkSafeLimitWarnings,
  DEFAULT_CRAWL_CONFIG,
  SAFE_LIMITS,
} from './config.js';
import type { PartialScanConfig } from './types.js';

describe('Configuration Module - Property Tests', () => {
  /**
   * **Feature: web-vulnerability-scanner, Property 18: Configuration Defaults**
   * *For any* partial ScanConfig, missing crawl values SHALL default to:
   * maxDepth=3, maxPages=100, timeout=300000, concurrency=5.
   * **Validates: Requirements 9.1, 9.2, 9.3, 9.4, 9.5, 9.6**
   */
  it('Property 18: Configuration Defaults', () => {
    fc.assert(
      fc.property(
        fc.webUrl({ validSchemes: ['https'] }),
        (targetUrl) => {
          // Create minimal config with only target
          const partial: PartialScanConfig = { target: targetUrl };
          const config = mergeConfig(partial);

          // Verify all defaults are applied
          expect(config.crawl.maxDepth).toBe(DEFAULT_CRAWL_CONFIG.maxDepth);
          expect(config.crawl.maxPages).toBe(DEFAULT_CRAWL_CONFIG.maxPages);
          expect(config.crawl.timeout).toBe(DEFAULT_CRAWL_CONFIG.timeout);
          expect(config.crawl.concurrency).toBe(DEFAULT_CRAWL_CONFIG.concurrency);
          expect(config.crawl.respectRobotsTxt).toBe(DEFAULT_CRAWL_CONFIG.respectRobotsTxt);
          expect(config.crawl.waitForDynamic).toBe(DEFAULT_CRAWL_CONFIG.waitForDynamic);
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 18 extended: Partial crawl config preserves provided values
   */
  it('Property 18 extended: Partial config values are preserved', () => {
    fc.assert(
      fc.property(
        fc.webUrl({ validSchemes: ['https'] }),
        fc.integer({ min: 1, max: 10 }),
        fc.integer({ min: 1, max: 1000 }),
        (targetUrl, maxDepth, maxPages) => {
          const partial: PartialScanConfig = {
            target: targetUrl,
            crawl: { maxDepth, maxPages },
          };
          const config = mergeConfig(partial);

          // Provided values should be preserved (within safe limits)
          expect(config.crawl.maxDepth).toBe(maxDepth);
          expect(config.crawl.maxPages).toBe(maxPages);
          // Other values should use defaults
          expect(config.crawl.timeout).toBe(DEFAULT_CRAWL_CONFIG.timeout);
          expect(config.crawl.concurrency).toBe(DEFAULT_CRAWL_CONFIG.concurrency);
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * **Feature: web-vulnerability-scanner, Property 19: Configuration Safe Limits**
   * *For any* ScanConfig with values exceeding safe limits, the values SHALL be
   * clamped to maximum safe values (maxDepth≤10, maxPages≤1000, concurrency≤20).
   * **Validates: Requirements 9.7**
   */
  it('Property 19: Configuration Safe Limits - Upper bounds', () => {
    fc.assert(
      fc.property(
        fc.webUrl({ validSchemes: ['https'] }),
        fc.integer({ min: SAFE_LIMITS.maxDepth.max + 1, max: 1000 }),
        fc.integer({ min: SAFE_LIMITS.maxPages.max + 1, max: 100000 }),
        fc.integer({ min: SAFE_LIMITS.concurrency.max + 1, max: 1000 }),
        (targetUrl, maxDepth, maxPages, concurrency) => {
          const partial: PartialScanConfig = {
            target: targetUrl,
            crawl: { maxDepth, maxPages, concurrency },
          };
          const config = mergeConfig(partial);

          // Values should be clamped to safe limits
          expect(config.crawl.maxDepth).toBe(SAFE_LIMITS.maxDepth.max);
          expect(config.crawl.maxPages).toBe(SAFE_LIMITS.maxPages.max);
          expect(config.crawl.concurrency).toBe(SAFE_LIMITS.concurrency.max);
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 19 extended: Lower bounds are also enforced
   */
  it('Property 19 extended: Configuration Safe Limits - Lower bounds', () => {
    fc.assert(
      fc.property(
        fc.webUrl({ validSchemes: ['https'] }),
        fc.integer({ min: -1000, max: SAFE_LIMITS.maxDepth.min - 1 }),
        fc.integer({ min: -1000, max: SAFE_LIMITS.maxPages.min - 1 }),
        fc.integer({ min: -1000, max: SAFE_LIMITS.concurrency.min - 1 }),
        (targetUrl, maxDepth, maxPages, concurrency) => {
          const partial: PartialScanConfig = {
            target: targetUrl,
            crawl: { maxDepth, maxPages, concurrency },
          };
          const config = mergeConfig(partial);

          // Values should be clamped to minimum safe limits
          expect(config.crawl.maxDepth).toBe(SAFE_LIMITS.maxDepth.min);
          expect(config.crawl.maxPages).toBe(SAFE_LIMITS.maxPages.min);
          expect(config.crawl.concurrency).toBe(SAFE_LIMITS.concurrency.min);
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 19 extended: Values within safe limits are preserved
   */
  it('Property 19 extended: Values within limits are preserved', () => {
    fc.assert(
      fc.property(
        fc.webUrl({ validSchemes: ['https'] }),
        fc.integer({ min: SAFE_LIMITS.maxDepth.min, max: SAFE_LIMITS.maxDepth.max }),
        fc.integer({ min: SAFE_LIMITS.maxPages.min, max: SAFE_LIMITS.maxPages.max }),
        fc.integer({ min: SAFE_LIMITS.concurrency.min, max: SAFE_LIMITS.concurrency.max }),
        (targetUrl, maxDepth, maxPages, concurrency) => {
          const partial: PartialScanConfig = {
            target: targetUrl,
            crawl: { maxDepth, maxPages, concurrency },
          };
          const config = mergeConfig(partial);

          // Values within limits should be preserved exactly
          expect(config.crawl.maxDepth).toBe(maxDepth);
          expect(config.crawl.maxPages).toBe(maxPages);
          expect(config.crawl.concurrency).toBe(concurrency);
        }
      ),
      { numRuns: 100 }
    );
  });
});

describe('Configuration Module - Warning Generation', () => {
  it('should generate warnings when values exceed safe limits', () => {
    const partial: PartialScanConfig = {
      target: 'https://example.com',
      crawl: {
        maxDepth: 100,
        maxPages: 10000,
        concurrency: 50,
      },
    };

    const warnings = checkSafeLimitWarnings(partial);

    expect(warnings.length).toBe(3);
    expect(warnings.some((w) => w.includes('maxDepth'))).toBe(true);
    expect(warnings.some((w) => w.includes('maxPages'))).toBe(true);
    expect(warnings.some((w) => w.includes('concurrency'))).toBe(true);
  });

  it('should not generate warnings for values within limits', () => {
    const partial: PartialScanConfig = {
      target: 'https://example.com',
      crawl: {
        maxDepth: 5,
        maxPages: 50,
        concurrency: 10,
      },
    };

    const warnings = checkSafeLimitWarnings(partial);
    expect(warnings.length).toBe(0);
  });
});
