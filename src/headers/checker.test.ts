/**
 * Property-based tests for security header checker
 * **Feature: web-vulnerability-scanner, Property 15: Security Header Detection**
 */

import { describe, it, expect } from 'vitest';
import fc from 'fast-check';
import { checkHeaders, getMissingHeaders, hasAllSecurityHeaders, getSecurityScore } from './checker.js';

const REQUIRED_HEADERS = [
  'Content-Security-Policy',
  'X-Frame-Options',
  'X-Content-Type-Options',
  'Strict-Transport-Security',
];

describe('Security Header Checker - Property Tests', () => {
  /**
   * **Feature: web-vulnerability-scanner, Property 15: Security Header Detection**
   * *For any* set of HTTP response headers, the header checker SHALL correctly identify
   * all missing security headers (CSP, X-Frame-Options, X-Content-Type-Options, HSTS)
   * and provide the header name and recommendation for each.
   * **Validates: Requirements 7.1, 7.2, 7.3, 7.4, 7.5**
   */
  it('Property 15: Missing headers are detected with recommendations', () => {
    fc.assert(
      fc.property(
        fc.subarray(REQUIRED_HEADERS),
        (presentHeaders) => {
          // Create headers object with only the selected headers
          const headers: Record<string, string> = {};
          for (const h of presentHeaders) {
            headers[h] = 'test-value';
          }

          const results = checkHeaders(headers);
          const missingHeaders = results.filter((r) => !r.present);

          // All required headers not in presentHeaders should be missing
          const expectedMissing = REQUIRED_HEADERS.filter((h) => !presentHeaders.includes(h));

          for (const expectedHeader of expectedMissing) {
            const result = missingHeaders.find((r) => r.header === expectedHeader);
            expect(result).toBeDefined();
            expect(result?.present).toBe(false);
            expect(result?.recommendation).toBeTruthy();
            expect(result?.recommendation.length).toBeGreaterThan(0);
          }
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 15 extended: Present headers are correctly identified
   */
  it('Property 15 extended: Present headers are correctly identified', () => {
    fc.assert(
      fc.property(
        fc.subarray(REQUIRED_HEADERS, { minLength: 1 }),
        fc.array(fc.string({ minLength: 1, maxLength: 50 }), { minLength: 1, maxLength: 4 }),
        (presentHeaders, values) => {
          const headers: Record<string, string> = {};
          presentHeaders.forEach((h, i) => {
            headers[h] = values[i % values.length];
          });

          const results = checkHeaders(headers);

          for (const header of presentHeaders) {
            const result = results.find((r) => r.header === header);
            expect(result).toBeDefined();
            expect(result?.present).toBe(true);
            expect(result?.value).toBe(headers[header]);
          }
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 15 extended: Case-insensitive header matching
   */
  it('Property 15 extended: Case-insensitive header matching', () => {
    fc.assert(
      fc.property(
        fc.constantFrom(...REQUIRED_HEADERS),
        fc.constantFrom('lowercase', 'UPPERCASE', 'MixedCase'),
        (header, caseType) => {
          let headerKey: string;
          switch (caseType) {
            case 'lowercase':
              headerKey = header.toLowerCase();
              break;
            case 'UPPERCASE':
              headerKey = header.toUpperCase();
              break;
            default:
              headerKey = header;
          }

          const headers: Record<string, string> = { [headerKey]: 'test-value' };
          const results = checkHeaders(headers);
          const result = results.find((r) => r.header === header);

          expect(result).toBeDefined();
          expect(result?.present).toBe(true);
        }
      ),
      { numRuns: 100 }
    );
  });
});

describe('Security Header Checker - Unit Tests', () => {
  it('should detect all missing headers when none present', () => {
    const results = checkHeaders({});
    const missing = getMissingHeaders({});

    expect(missing.length).toBe(6); // All 6 security headers
    missing.forEach((result) => {
      expect(result.present).toBe(false);
      expect(result.recommendation).toBeTruthy();
    });
  });

  it('should return empty missing list when all headers present', () => {
    const headers: Record<string, string> = {
      'Content-Security-Policy': "default-src 'self'",
      'X-Frame-Options': 'DENY',
      'X-Content-Type-Options': 'nosniff',
      'Strict-Transport-Security': 'max-age=31536000',
      'X-XSS-Protection': '1; mode=block',
      'Referrer-Policy': 'strict-origin-when-cross-origin',
    };

    const missing = getMissingHeaders(headers);
    expect(missing.length).toBe(0);
    expect(hasAllSecurityHeaders(headers)).toBe(true);
  });

  it('should calculate correct security score', () => {
    // No headers = 0%
    expect(getSecurityScore({})).toBe(0);

    // All headers = 100%
    const allHeaders: Record<string, string> = {
      'Content-Security-Policy': 'test',
      'X-Frame-Options': 'test',
      'X-Content-Type-Options': 'test',
      'Strict-Transport-Security': 'test',
      'X-XSS-Protection': 'test',
      'Referrer-Policy': 'test',
    };
    expect(getSecurityScore(allHeaders)).toBe(100);

    // Half headers = ~50%
    const halfHeaders: Record<string, string> = {
      'Content-Security-Policy': 'test',
      'X-Frame-Options': 'test',
      'X-Content-Type-Options': 'test',
    };
    expect(getSecurityScore(halfHeaders)).toBe(50);
  });

  it('should assign correct severity to missing headers', () => {
    const results = checkHeaders({});

    const csp = results.find((r) => r.header === 'Content-Security-Policy');
    expect(csp?.severity).toBe('medium');

    const hsts = results.find((r) => r.header === 'Strict-Transport-Security');
    expect(hsts?.severity).toBe('high');

    const xContentType = results.find((r) => r.header === 'X-Content-Type-Options');
    expect(xContentType?.severity).toBe('low');
  });
});
