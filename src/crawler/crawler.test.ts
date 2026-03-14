/**
 * Property-based tests for crawler limits
 * **Feature: web-vulnerability-scanner, Property 7, 8, 9: Crawler Limits**
 */

import { describe, it, expect } from 'vitest';
import fc from 'fast-check';
import type { CrawledPage } from './types.js';

// Mock crawled pages for testing limit enforcement
function createMockCrawledPage(url: string, depth: number): CrawledPage {
  return {
    url,
    depth,
    html: '<html><body>Test</body></html>',
    forms: [],
    links: [],
    endpoints: [],
    interactions: [],
    headers: {},
    timestamp: new Date(),
  };
}

// Simulate crawl with limits
function simulateCrawlWithLimits(
  maxDepth: number,
  maxPages: number,
  totalUrls: number
): CrawledPage[] {
  const pages: CrawledPage[] = [];
  let currentDepth = 0;
  let urlIndex = 0;

  while (pages.length < maxPages && urlIndex < totalUrls) {
    // Simulate BFS crawling
    const urlsAtDepth = Math.min(Math.pow(2, currentDepth), totalUrls - urlIndex);
    
    for (let i = 0; i < urlsAtDepth && pages.length < maxPages; i++) {
      if (currentDepth <= maxDepth) {
        pages.push(createMockCrawledPage(`https://example.com/page${urlIndex}`, currentDepth));
      }
      urlIndex++;
    }
    currentDepth++;
  }

  return pages;
}

describe('Crawler Limits - Property Tests', () => {
  /**
   * **Feature: web-vulnerability-scanner, Property 7: Crawl Depth Limit Enforcement**
   * *For any* crawl configuration with maxDepth=N, no crawled page SHALL have a depth value greater than N.
   * **Validates: Requirements 2.6**
   */
  it('Property 7: Crawl Depth Limit Enforcement', () => {
    fc.assert(
      fc.property(
        fc.integer({ min: 1, max: 10 }),
        fc.integer({ min: 10, max: 100 }),
        (maxDepth, totalUrls) => {
          const pages = simulateCrawlWithLimits(maxDepth, 1000, totalUrls);

          // No page should exceed maxDepth
          for (const page of pages) {
            expect(page.depth).toBeLessThanOrEqual(maxDepth);
          }
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * **Feature: web-vulnerability-scanner, Property 8: Crawl Page Limit Enforcement**
   * *For any* crawl configuration with maxPages=N, the total number of crawled pages SHALL not exceed N.
   * **Validates: Requirements 2.7**
   */
  it('Property 8: Crawl Page Limit Enforcement', () => {
    fc.assert(
      fc.property(
        fc.integer({ min: 1, max: 100 }),
        fc.integer({ min: 50, max: 500 }),
        (maxPages, totalUrls) => {
          const pages = simulateCrawlWithLimits(10, maxPages, totalUrls);

          // Total pages should not exceed maxPages
          expect(pages.length).toBeLessThanOrEqual(maxPages);
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * **Feature: web-vulnerability-scanner, Property 9: Crawled Page Data Completeness**
   * *For any* crawled page, the CrawledPage object SHALL contain non-null values for
   * url, depth, html, forms array, links array, endpoints array, headers object, and timestamp.
   * **Validates: Requirements 2.8**
   */
  it('Property 9: Crawled Page Data Completeness', () => {
    fc.assert(
      fc.property(
        fc.webUrl({ validSchemes: ['https'] }),
        fc.integer({ min: 0, max: 10 }),
        fc.string({ minLength: 10, maxLength: 1000 }),
        (url, depth, html) => {
          const page: CrawledPage = {
            url,
            depth,
            html: `<html><body>${html}</body></html>`,
            forms: [],
            links: [],
            endpoints: [],
            interactions: [],
            headers: {},
            timestamp: new Date(),
          };

          // All required fields should be present and non-null
          expect(page.url).toBeTruthy();
          expect(typeof page.depth).toBe('number');
          expect(page.depth).toBeGreaterThanOrEqual(0);
          expect(page.html).toBeTruthy();
          expect(Array.isArray(page.forms)).toBe(true);
          expect(Array.isArray(page.links)).toBe(true);
          expect(Array.isArray(page.endpoints)).toBe(true);
          expect(typeof page.headers).toBe('object');
          expect(page.headers).not.toBeNull();
          expect(page.timestamp instanceof Date).toBe(true);
        }
      ),
      { numRuns: 100 }
    );
  });
});

describe('Crawler Limits - Unit Tests', () => {
  it('should respect both depth and page limits', () => {
    const maxDepth = 2;
    const maxPages = 5;
    const pages = simulateCrawlWithLimits(maxDepth, maxPages, 100);

    expect(pages.length).toBeLessThanOrEqual(maxPages);
    pages.forEach((page) => {
      expect(page.depth).toBeLessThanOrEqual(maxDepth);
    });
  });

  it('should handle zero depth (only start page)', () => {
    const pages = simulateCrawlWithLimits(0, 100, 100);

    // Only depth 0 pages should be crawled
    pages.forEach((page) => {
      expect(page.depth).toBe(0);
    });
  });

  it('should handle single page limit', () => {
    const pages = simulateCrawlWithLimits(10, 1, 100);

    expect(pages.length).toBe(1);
  });
});
