/**
 * Property-based tests for URL utilities
 * **Feature: web-vulnerability-scanner, Property 1, 2, 3: URL Validation**
 */

import { describe, it, expect } from 'vitest';
import fc from 'fast-check';
import { parseURL, normalizeURL, isValidURL, isSameOrigin, extractParams } from './url.js';

describe('URL Utilities - Property Tests', () => {
  /**
   * **Feature: web-vulnerability-scanner, Property 1: Valid URL Acceptance**
   * *For any* well-formed URL string with valid protocol (http/https), hostname,
   * and optional path/query, the URL parser SHALL accept it and return a valid ParsedURL object.
   * **Validates: Requirements 1.1**
   */
  it('Property 1: Valid URL Acceptance', () => {
    fc.assert(
      fc.property(
        fc.webUrl({ validSchemes: ['http', 'https'] }),
        (validUrl) => {
          const parsed = parseURL(validUrl);
          expect(parsed.isValid).toBe(true);
          expect(parsed.hostname).toBeTruthy();
          expect(['http', 'https']).toContain(parsed.protocol);
          expect(parsed.normalized).toBeTruthy();
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * **Feature: web-vulnerability-scanner, Property 2: Invalid URL Rejection**
   * *For any* malformed URL string (missing hostname, invalid characters, malformed protocol),
   * the URL parser SHALL reject it and return isValid=false.
   * **Validates: Requirements 1.2**
   */
  it('Property 2: Invalid URL Rejection', () => {
    // Test empty and whitespace
    expect(parseURL('').isValid).toBe(false);
    expect(parseURL('   ').isValid).toBe(false);
    
    // Test invalid protocols
    expect(parseURL('ftp://example.com').isValid).toBe(false);
    expect(parseURL('file:///path').isValid).toBe(false);
    
    // Test missing hostname - these get normalized with https:// prefix
    // so we test the isValidURL function directly for protocol-included URLs
    expect(isValidURL('http://')).toBe(false);
    expect(isValidURL('https://')).toBe(false);
    expect(isValidURL('http:///')).toBe(false);
  });

  /**
   * Property 2 extended: Random invalid strings
   */
  it('Property 2 extended: Random strings without protocol are normalized', () => {
    fc.assert(
      fc.property(
        fc.string().filter(s => !s.startsWith('http://') && !s.startsWith('https://')),
        (randomString) => {
          const normalized = normalizeURL(randomString);
          // If the string is not empty, it should be prepended with https://
          if (randomString.trim()) {
            expect(normalized.startsWith('https://')).toBe(true);
          }
          return true;
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * **Feature: web-vulnerability-scanner, Property 3: Protocol Auto-Prepend**
   * *For any* URL string without a protocol prefix, the normalizeURL function
   * SHALL prepend "https://" and the resulting URL SHALL be valid.
   * **Validates: Requirements 1.3**
   */
  it('Property 3: Protocol Auto-Prepend', () => {
    fc.assert(
      fc.property(
        fc.webUrl({ validSchemes: ['https'] }).map(url => url.replace(/^https:\/\//, '')),
        (urlWithoutProtocol) => {
          const normalized = normalizeURL(urlWithoutProtocol);
          expect(normalized.startsWith('https://')).toBe(true);
          expect(isValidURL(normalized)).toBe(true);
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 3 extended: URLs with http:// should not be modified
   */
  it('Property 3 extended: URLs with existing protocol are preserved', () => {
    fc.assert(
      fc.property(
        fc.webUrl({ validSchemes: ['http', 'https'] }),
        (urlWithProtocol) => {
          const normalized = normalizeURL(urlWithProtocol);
          // Should preserve the original protocol
          if (urlWithProtocol.startsWith('http://')) {
            expect(normalized.startsWith('http://')).toBe(true);
          } else if (urlWithProtocol.startsWith('https://')) {
            expect(normalized.startsWith('https://')).toBe(true);
          }
          return true;
        }
      ),
      { numRuns: 100 }
    );
  });
});

describe('URL Utilities - isSameOrigin', () => {
  it('should return true for same origin URLs', () => {
    fc.assert(
      fc.property(
        fc.webUrl({ validSchemes: ['https'] }),
        fc.webPath().filter(p => !p.startsWith('//')),  // filter out protocol-relative paths
        (baseUrl, path) => {
          const url1 = baseUrl;
          // Ensure path starts with / for proper URL resolution
          const safePath = path.startsWith('/') ? path : `/${path}`;
          const url2 = new URL(safePath, baseUrl).href;
          expect(isSameOrigin(url1, url2)).toBe(true);
        }
      ),
      { numRuns: 100 }
    );
  });

  it('should return false for different origin URLs', () => {
    expect(isSameOrigin('https://example.com', 'https://other.com')).toBe(false);
    expect(isSameOrigin('http://example.com', 'https://example.com')).toBe(false);
    expect(isSameOrigin('https://example.com:8080', 'https://example.com')).toBe(false);
  });
});

describe('URL Utilities - extractParams', () => {
  it('should extract all query parameters', () => {
    fc.assert(
      fc.property(
        fc.dictionary(
          fc.string({ minLength: 1 }).filter(s => /^[a-zA-Z][a-zA-Z0-9]*$/.test(s)),
          fc.string().filter(s => !s.includes('&') && !s.includes('='))
        ),
        (paramsObj) => {
          const entries = Object.entries(paramsObj);
          if (entries.length === 0) return true;

          const queryString = entries
            .map(([k, v]) => `${encodeURIComponent(k)}=${encodeURIComponent(v)}`)
            .join('&');
          const url = `https://example.com?${queryString}`;
          
          const extracted = extractParams(url);
          
          for (const [key, value] of entries) {
            expect(extracted.get(key)).toBe(value);
          }
          return true;
        }
      ),
      { numRuns: 100 }
    );
  });
});
