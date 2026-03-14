/**
 * Property-based tests for HTML element extraction
 * **Feature: web-vulnerability-scanner, Property 4, 5: Element Extraction**
 */

import { describe, it, expect } from 'vitest';
import fc from 'fast-check';
import {
  extractForms,
  extractLinks,
  extractInteractiveElements,
  extractEndpoints,
  extractUrlParams,
} from './extractor.js';

// Helper to generate valid HTML form
function generateFormHtml(
  action: string,
  method: string,
  inputs: Array<{ name: string; type: string }>
): string {
  const inputsHtml = inputs
    .map((i) => `<input type="${i.type}" name="${i.name}" />`)
    .join('\n');
  return `<form action="${action}" method="${method}">${inputsHtml}</form>`;
}

// Helper to generate valid HTML with links
function generateLinksHtml(links: string[]): string {
  return links.map((href) => `<a href="${href}">Link</a>`).join('\n');
}

describe('Element Extraction - Property Tests', () => {
  /**
   * **Feature: web-vulnerability-scanner, Property 4: Form and Element Extraction Completeness**
   * *For any* HTML document containing forms and interactive elements, the element extractor
   * SHALL discover and return all form elements with their inputs, and all buttons/interactive elements.
   * **Validates: Requirements 2.3**
   */
  it('Property 4: Form Extraction Completeness', () => {
    fc.assert(
      fc.property(
        fc.array(
          fc.record({
            action: fc.webPath(),
            method: fc.constantFrom('GET', 'POST'),
            inputs: fc.array(
              fc.record({
                name: fc.string({ minLength: 1, maxLength: 20 }).filter((s) => /^[a-zA-Z][a-zA-Z0-9_]*$/.test(s)),
                type: fc.constantFrom('text', 'password', 'email', 'hidden', 'submit'),
              }),
              { minLength: 1, maxLength: 5 }
            ),
          }),
          { minLength: 1, maxLength: 3 }
        ),
        (formDefs) => {
          const html = formDefs.map((f) => generateFormHtml(f.action, f.method, f.inputs)).join('\n');
          const baseUrl = 'https://example.com';
          const forms = extractForms(html, baseUrl);

          // Should extract all forms
          expect(forms.length).toBe(formDefs.length);

          // Each form should have correct method
          formDefs.forEach((def, i) => {
            expect(forms[i].method).toBe(def.method);
            // Each form should have all inputs
            expect(forms[i].inputs.length).toBe(def.inputs.length);
          });
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 4 extended: Button extraction
   */
  it('Property 4 extended: Button Extraction', () => {
    fc.assert(
      fc.property(
        fc.array(
          fc.record({
            text: fc.string({ minLength: 1, maxLength: 20 }).filter((s) => s.trim().length > 0),
            id: fc.option(fc.string({ minLength: 1, maxLength: 10 }).filter((s) => /^[a-zA-Z][a-zA-Z0-9]*$/.test(s))),
          }),
          { minLength: 1, maxLength: 5 }
        ),
        (buttonDefs) => {
          const html = buttonDefs
            .map((b) => `<button${b.id ? ` id="${b.id}"` : ''}>${b.text}</button>`)
            .join('\n');
          const elements = extractInteractiveElements(html);

          // Should extract all buttons
          const buttons = elements.filter((e) => e.type === 'button');
          expect(buttons.length).toBe(buttonDefs.length);
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * **Feature: web-vulnerability-scanner, Property 5: URL Parameter Extraction**
   * *For any* URL containing query parameters, the parameter extractor SHALL correctly
   * parse and return all parameter names and values.
   * **Validates: Requirements 2.4**
   */
  it('Property 5: URL Parameter Extraction', () => {
    fc.assert(
      fc.property(
        fc.dictionary(
          fc.string({ minLength: 1, maxLength: 10 }).filter((s) => /^[a-zA-Z][a-zA-Z0-9]*$/.test(s)),
          fc.string({ maxLength: 20 }).filter((s) => !s.includes('&') && !s.includes('=') && !s.includes('#'))
        ),
        (paramsObj) => {
          const entries = Object.entries(paramsObj);
          if (entries.length === 0) return true;

          const queryString = entries
            .map(([k, v]) => `${encodeURIComponent(k)}=${encodeURIComponent(v)}`)
            .join('&');
          const url = `https://example.com/path?${queryString}`;

          const extracted = extractUrlParams(url);

          // Should extract all parameters
          for (const [key, value] of entries) {
            expect(extracted.get(key)).toBe(value);
          }
          return true;
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 5 extended: Link extraction preserves URLs
   */
  it('Property 5 extended: Link Extraction', () => {
    fc.assert(
      fc.property(
        fc.array(
          fc.webPath().filter((p) => p.length > 0 && !p.startsWith('#') && !p.startsWith('//')),
          { minLength: 1, maxLength: 5 }
        ),
        (paths) => {
          // Filter out paths that would be invalid URLs
          const validPaths = paths.filter((p) => {
            try {
              new URL(p, 'https://example.com');
              return true;
            } catch {
              return false;
            }
          });

          if (validPaths.length === 0) return true;

          const baseUrl = 'https://example.com';
          const html = generateLinksHtml(validPaths);
          const links = extractLinks(html, baseUrl);

          // Should extract links (may have duplicates removed due to Set)
          expect(links.length).toBeGreaterThanOrEqual(1);

          // All links should be absolute URLs
          links.forEach((link) => {
            expect(link.startsWith('https://') || link.startsWith('http://')).toBe(true);
          });
        }
      ),
      { numRuns: 100 }
    );
  });
});

describe('Element Extraction - Endpoint Extraction', () => {
  it('should extract endpoints from forms', () => {
    const html = `
      <form action="/login" method="POST">
        <input name="username" type="text" />
        <input name="password" type="password" />
      </form>
      <form action="/search" method="GET">
        <input name="q" type="text" />
      </form>
    `;
    const baseUrl = 'https://example.com';
    const endpoints = extractEndpoints(html, baseUrl);

    expect(endpoints.length).toBe(2);

    const loginEndpoint = endpoints.find((e) => e.url.includes('/login'));
    expect(loginEndpoint).toBeDefined();
    expect(loginEndpoint?.method).toBe('POST');
    expect(loginEndpoint?.params).toContain('username');
    expect(loginEndpoint?.params).toContain('password');
    expect(loginEndpoint?.source).toBe('form');

    const searchEndpoint = endpoints.find((e) => e.url.includes('/search'));
    expect(searchEndpoint).toBeDefined();
    expect(searchEndpoint?.method).toBe('GET');
    expect(searchEndpoint?.params).toContain('q');
  });

  it('should extract endpoints from links with query params', () => {
    const html = `
      <a href="/api/users?page=1&limit=10">Users</a>
      <a href="/api/posts?category=tech">Posts</a>
    `;
    const baseUrl = 'https://example.com';
    const endpoints = extractEndpoints(html, baseUrl);

    expect(endpoints.length).toBe(2);

    const usersEndpoint = endpoints.find((e) => e.url.includes('/api/users'));
    expect(usersEndpoint).toBeDefined();
    expect(usersEndpoint?.method).toBe('GET');
    expect(usersEndpoint?.params).toContain('page');
    expect(usersEndpoint?.params).toContain('limit');
    expect(usersEndpoint?.source).toBe('link');
  });
});

describe('Element Extraction - Edge Cases', () => {
  it('should handle empty HTML', () => {
    const html = '';
    const baseUrl = 'https://example.com';

    expect(extractForms(html, baseUrl)).toEqual([]);
    expect(extractLinks(html, baseUrl)).toEqual([]);
    expect(extractInteractiveElements(html)).toEqual([]);
    expect(extractEndpoints(html, baseUrl)).toEqual([]);
  });

  it('should handle HTML without forms or links', () => {
    const html = '<div><p>Hello World</p></div>';
    const baseUrl = 'https://example.com';

    expect(extractForms(html, baseUrl)).toEqual([]);
    expect(extractLinks(html, baseUrl)).toEqual([]);
  });

  it('should skip javascript: and mailto: links', () => {
    const html = `
      <a href="javascript:void(0)">JS Link</a>
      <a href="mailto:test@example.com">Email</a>
      <a href="/valid">Valid</a>
    `;
    const baseUrl = 'https://example.com';
    const links = extractLinks(html, baseUrl);

    expect(links.length).toBe(1);
    expect(links[0]).toBe('https://example.com/valid');
  });
});
