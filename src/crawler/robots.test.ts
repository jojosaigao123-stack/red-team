/**
 * Property-based tests for robots.txt parsing
 * **Feature: web-vulnerability-scanner, Property 6: Robots.txt Compliance**
 */

import { describe, it, expect } from 'vitest';
import fc from 'fast-check';
import { parseRobotsTxt, isUrlAllowed } from './robots.js';

describe('Robots.txt Parser - Property Tests', () => {
  /**
   * **Feature: web-vulnerability-scanner, Property 6: Robots.txt Compliance**
   * *For any* robots.txt content and URL, the crawler SHALL correctly determine
   * if the URL is allowed or disallowed based on the directives.
   * **Validates: Requirements 2.5**
   */
  it('Property 6: Disallow rules block matching paths', () => {
    fc.assert(
      fc.property(
        fc.array(
          fc.webPath().filter((p) => p.length > 1 && p.startsWith('/') && !p.includes('*') && !p.includes('$')),
          { minLength: 1, maxLength: 5 }
        ),
        (disallowPaths) => {
          // Create robots.txt with disallow rules
          const robotsTxt = `User-agent: *\n${disallowPaths.map((p) => `Disallow: ${p}`).join('\n')}`;
          const config = parseRobotsTxt(robotsTxt);

          // Each disallowed path should be blocked
          for (const path of disallowPaths) {
            expect(isUrlAllowed(config, path)).toBe(false);
          }
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 6 extended: Allow rules permit matching paths
   */
  it('Property 6 extended: Allow rules permit matching paths', () => {
    fc.assert(
      fc.property(
        fc.webPath().filter((p) => p.length > 1 && p.startsWith('/') && !p.includes('*')),
        (allowPath) => {
          // Create robots.txt with allow rule
          const robotsTxt = `User-agent: *\nAllow: ${allowPath}`;
          const config = parseRobotsTxt(robotsTxt);

          // Allowed path should be permitted
          expect(isUrlAllowed(config, allowPath)).toBe(true);
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 6 extended: Empty robots.txt allows all
   */
  it('Property 6 extended: Empty robots.txt allows all paths', () => {
    fc.assert(
      fc.property(
        fc.webPath().filter((p) => p.length > 0),
        (path) => {
          const config = parseRobotsTxt('');
          expect(isUrlAllowed(config, path)).toBe(true);
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 6 extended: Disallow all blocks everything
   */
  it('Property 6 extended: Disallow / blocks all paths', () => {
    fc.assert(
      fc.property(
        fc.webPath().filter((p) => p.length > 0 && p.startsWith('/')),
        (path) => {
          const robotsTxt = 'User-agent: *\nDisallow: /';
          const config = parseRobotsTxt(robotsTxt);
          expect(isUrlAllowed(config, path)).toBe(false);
        }
      ),
      { numRuns: 100 }
    );
  });
});

describe('Robots.txt Parser - Parsing', () => {
  it('should parse user-agent and disallow directives', () => {
    const robotsTxt = `
User-agent: *
Disallow: /admin
Disallow: /private

User-agent: Googlebot
Disallow: /secret
Allow: /public
    `;

    const config = parseRobotsTxt(robotsTxt);

    expect(config.rules.length).toBe(2);
    expect(config.rules[0].userAgent).toBe('*');
    expect(config.rules[0].disallow).toContain('/admin');
    expect(config.rules[0].disallow).toContain('/private');
    expect(config.rules[1].userAgent).toBe('Googlebot');
    expect(config.rules[1].disallow).toContain('/secret');
    expect(config.rules[1].allow).toContain('/public');
  });

  it('should parse sitemap directives', () => {
    const robotsTxt = `
User-agent: *
Disallow: /admin

Sitemap: https://example.com/sitemap.xml
Sitemap: https://example.com/sitemap2.xml
    `;

    const config = parseRobotsTxt(robotsTxt);

    expect(config.sitemaps.length).toBe(2);
    expect(config.sitemaps).toContain('https://example.com/sitemap.xml');
    expect(config.sitemaps).toContain('https://example.com/sitemap2.xml');
  });

  it('should parse crawl-delay directive', () => {
    const robotsTxt = `
User-agent: *
Crawl-delay: 10
Disallow: /admin
    `;

    const config = parseRobotsTxt(robotsTxt);

    expect(config.crawlDelay).toBe(10);
  });

  it('should ignore comments', () => {
    const robotsTxt = `
# This is a comment
User-agent: *
# Another comment
Disallow: /admin
    `;

    const config = parseRobotsTxt(robotsTxt);

    expect(config.rules.length).toBe(1);
    expect(config.rules[0].disallow).toContain('/admin');
  });
});

describe('Robots.txt Parser - URL Checking', () => {
  it('should handle wildcard patterns', () => {
    const robotsTxt = `
User-agent: *
Disallow: /admin/*
Disallow: /*.pdf
    `;

    const config = parseRobotsTxt(robotsTxt);

    expect(isUrlAllowed(config, '/admin/users')).toBe(false);
    expect(isUrlAllowed(config, '/admin/settings')).toBe(false);
    expect(isUrlAllowed(config, '/documents/file.pdf')).toBe(false);
    expect(isUrlAllowed(config, '/public')).toBe(true);
  });

  it('should handle end anchor $', () => {
    const robotsTxt = `
User-agent: *
Disallow: /admin$
    `;

    const config = parseRobotsTxt(robotsTxt);

    expect(isUrlAllowed(config, '/admin')).toBe(false);
    expect(isUrlAllowed(config, '/admin/')).toBe(true);
    expect(isUrlAllowed(config, '/admin/users')).toBe(true);
  });

  it('should prioritize longer allow patterns over shorter disallow', () => {
    const robotsTxt = `
User-agent: *
Disallow: /admin
Allow: /admin/public
    `;

    const config = parseRobotsTxt(robotsTxt);

    expect(isUrlAllowed(config, '/admin')).toBe(false);
    expect(isUrlAllowed(config, '/admin/secret')).toBe(false);
    expect(isUrlAllowed(config, '/admin/public')).toBe(true);
    expect(isUrlAllowed(config, '/admin/public/file.txt')).toBe(true);
  });
});
