/**
 * Property-based tests for CLI
 * **Feature: web-vulnerability-scanner, Property 20, 21: CLI**
 */

import { describe, it, expect } from 'vitest';
import fc from 'fast-check';
import { parseArgs, validateOptions } from './parser.js';
import type { CLIOptions } from './types.js';

describe('CLI - Property Tests', () => {
  /**
   * **Feature: web-vulnerability-scanner, Property 20: CLI Argument Parsing**
   * *For any* valid CLI argument array containing target URL and optional flags,
   * the parser SHALL correctly extract all values into a CLIOptions object.
   * **Validates: Requirements 11.1, 11.2**
   */
  it('Property 20: CLI Argument Parsing', () => {
    fc.assert(
      fc.property(
        fc.webUrl({ validSchemes: ['https'] }),
        fc.integer({ min: 1, max: 10 }),
        fc.integer({ min: 1, max: 1000 }),
        fc.integer({ min: 10, max: 3600 }),
        fc.boolean(),
        (targetUrl, depth, maxPages, timeout, verbose) => {
          const args = [
            targetUrl,
            '-d', String(depth),
            '-p', String(maxPages),
            '-t', String(timeout),
          ];
          if (verbose) args.push('-v');

          const options = parseArgs(args);

          expect(options.target).toBe(targetUrl);
          expect(options.depth).toBe(depth);
          expect(options.maxPages).toBe(maxPages);
          expect(options.timeout).toBe(timeout);
          expect(options.verbose).toBe(verbose);
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 20 extended: Default values are applied
   */
  it('Property 20 extended: Default values applied', () => {
    fc.assert(
      fc.property(
        fc.webUrl({ validSchemes: ['https'] }),
        (targetUrl) => {
          const options = parseArgs([targetUrl]);

          expect(options.target).toBe(targetUrl);
          expect(options.depth).toBe(3); // default
          expect(options.maxPages).toBe(100); // default
          expect(options.timeout).toBe(300); // default
          expect(options.output).toBe('./scan-report.json'); // default
          expect(options.verbose).toBe(false); // default
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * **Feature: web-vulnerability-scanner, Property 21: Error Exit Code**
   * *For any* error condition during scanning, the CLI SHALL exit with a non-zero exit code.
   * **Validates: Requirements 11.4**
   */
  it('Property 21: Validation errors for invalid options', () => {
    fc.assert(
      fc.property(
        fc.integer({ min: 11, max: 100 }), // Invalid depth > 10
        fc.integer({ min: 1001, max: 10000 }), // Invalid maxPages > 1000
        (invalidDepth, invalidMaxPages) => {
          const options: CLIOptions = {
            target: 'https://example.com',
            depth: invalidDepth,
            maxPages: invalidMaxPages,
          };

          const errors = validateOptions(options);

          // Should have validation errors
          expect(errors.length).toBeGreaterThan(0);
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 21 extended: Missing target produces error
   */
  it('Property 21 extended: Missing target produces validation error', () => {
    const options: CLIOptions = {
      target: '',
      depth: 3,
      maxPages: 100,
    };

    const errors = validateOptions(options);

    expect(errors.length).toBeGreaterThan(0);
    expect(errors.some((e) => e.includes('Target'))).toBe(true);
  });
});

describe('CLI - Unit Tests', () => {
  it('should parse all long-form options', () => {
    const args = [
      'https://example.com',
      '--output', 'report.json',
      '--depth', '5',
      '--max-pages', '50',
      '--timeout', '600',
      '--concurrency', '10',
      '--llm-provider', 'openai',
      '--llm-model', 'gpt-4',
      '--verbose',
    ];

    const options = parseArgs(args);

    expect(options.target).toBe('https://example.com');
    expect(options.output).toBe('report.json');
    expect(options.depth).toBe(5);
    expect(options.maxPages).toBe(50);
    expect(options.timeout).toBe(600);
    expect(options.concurrency).toBe(10);
    expect(options.llmProvider).toBe('openai');
    expect(options.llmModel).toBe('gpt-4');
    expect(options.verbose).toBe(true);
  });

  it('should validate valid options without errors', () => {
    const options: CLIOptions = {
      target: 'https://example.com',
      depth: 5,
      maxPages: 100,
      timeout: 300,
      concurrency: 5,
    };

    const errors = validateOptions(options);

    expect(errors.length).toBe(0);
  });

  it('should catch all invalid option ranges', () => {
    const options: CLIOptions = {
      target: 'https://example.com',
      depth: 0, // Invalid: < 1
      maxPages: 0, // Invalid: < 1
      timeout: 5, // Invalid: < 10
      concurrency: 25, // Invalid: > 20
    };

    const errors = validateOptions(options);

    expect(errors.length).toBe(4);
  });
});
