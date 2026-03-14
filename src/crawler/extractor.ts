// HTML element extraction module

import * as cheerio from 'cheerio';
import type { FormElement, InputField, Endpoint, InteractiveElement } from './types.js';
import { extractParams } from '../utils/url.js';

/**
 * Extract all forms from HTML
 */
export function extractForms(html: string, baseUrl: string): FormElement[] {
  const $ = cheerio.load(html);
  const forms: FormElement[] = [];

  $('form').each((_, element) => {
    const $form = $(element);
    const action = $form.attr('action') || '';
    const method = ($form.attr('method') || 'GET').toUpperCase();

    const inputs: InputField[] = [];

    // Extract input fields
    $form.find('input, textarea, select').each((_, inputEl) => {
      const $input = $(inputEl);
      const tagName = inputEl.tagName.toLowerCase();

      inputs.push({
        name: $input.attr('name') || '',
        type: tagName === 'input' ? ($input.attr('type') || 'text') : tagName,
        id: $input.attr('id'),
        placeholder: $input.attr('placeholder'),
        required: $input.attr('required') !== undefined,
      });
    });

    // Resolve action URL
    let resolvedAction = action;
    if (action && !action.startsWith('http') && !action.startsWith('//')) {
      try {
        resolvedAction = new URL(action, baseUrl).href;
      } catch {
        resolvedAction = action;
      }
    }

    forms.push({
      action: resolvedAction,
      method,
      inputs,
    });
  });

  return forms;
}

/**
 * Extract all links from HTML
 */
export function extractLinks(html: string, baseUrl: string): string[] {
  const $ = cheerio.load(html);
  const links: Set<string> = new Set();

  $('a[href]').each((_, element) => {
    const href = $(element).attr('href');
    if (href && !href.startsWith('#') && !href.startsWith('javascript:') && !href.startsWith('mailto:')) {
      try {
        const absoluteUrl = new URL(href, baseUrl).href;
        links.add(absoluteUrl);
      } catch {
        // Invalid URL, skip
      }
    }
  });

  return Array.from(links);
}

/**
 * Extract interactive elements (buttons, clickable elements)
 */
export function extractInteractiveElements(html: string): InteractiveElement[] {
  const $ = cheerio.load(html);
  const elements: InteractiveElement[] = [];

  // Extract buttons
  $('button, input[type="button"], input[type="submit"]').each((_, element) => {
    const $el = $(element);
    const selector = buildSelector($, element);

    elements.push({
      selector,
      type: 'button',
      text: $el.text().trim() || $el.attr('value') || '',
    });
  });

  // Extract dropdown triggers
  $('[data-toggle="dropdown"], .dropdown-toggle').each((_, element) => {
    const $el = $(element);
    const selector = buildSelector($, element);

    elements.push({
      selector,
      type: 'dropdown',
      text: $el.text().trim(),
    });
  });

  // Extract tab triggers
  $('[data-toggle="tab"], [role="tab"], .nav-link').each((_, element) => {
    const $el = $(element);
    const selector = buildSelector($, element);

    elements.push({
      selector,
      type: 'tab',
      text: $el.text().trim(),
    });
  });

  // Extract modal triggers
  $('[data-toggle="modal"], [data-bs-toggle="modal"]').each((_, element) => {
    const $el = $(element);
    const selector = buildSelector($, element);

    elements.push({
      selector,
      type: 'modal',
      text: $el.text().trim(),
    });
  });

  return elements;
}

/**
 * Extract endpoints from links and forms
 */
export function extractEndpoints(html: string, baseUrl: string): Endpoint[] {
  const $ = cheerio.load(html);
  const endpoints: Endpoint[] = [];
  const seen = new Set<string>();

  // Extract from links
  $('a[href]').each((_, element) => {
    const href = $(element).attr('href');
    if (href && !href.startsWith('#') && !href.startsWith('javascript:')) {
      try {
        const url = new URL(href, baseUrl);
        const key = `GET:${url.pathname}`;
        if (!seen.has(key)) {
          seen.add(key);
          const params = Array.from(url.searchParams.keys());
          endpoints.push({
            url: url.origin + url.pathname,
            method: 'GET',
            params,
            source: 'link',
          });
        }
      } catch {
        // Invalid URL, skip
      }
    }
  });

  // Extract from forms
  $('form').each((_, element) => {
    const $form = $(element);
    const action = $form.attr('action') || '';
    const method = ($form.attr('method') || 'GET').toUpperCase();

    try {
      const url = new URL(action || baseUrl, baseUrl);
      const key = `${method}:${url.pathname}`;
      if (!seen.has(key)) {
        seen.add(key);
        const params: string[] = [];
        $form.find('input[name], textarea[name], select[name]').each((_, inputEl) => {
          const name = $(inputEl).attr('name');
          if (name) params.push(name);
        });
        endpoints.push({
          url: url.origin + url.pathname,
          method,
          params,
          source: 'form',
        });
      }
    } catch {
      // Invalid URL, skip
    }
  });

  return endpoints;
}

/**
 * Extract URL parameters from a URL string
 */
export function extractUrlParams(url: string): Map<string, string> {
  return extractParams(url);
}

/**
 * Build a CSS selector for an element
 */
function buildSelector($: cheerio.CheerioAPI, element: cheerio.Element): string {
  const $el = $(element);
  const id = $el.attr('id');
  if (id) return `#${id}`;

  const classes = $el.attr('class');
  const tagName = element.tagName.toLowerCase();

  if (classes) {
    const classList = classes.split(/\s+/).filter((c) => c.length > 0);
    if (classList.length > 0) {
      return `${tagName}.${classList.slice(0, 2).join('.')}`;
    }
  }

  return tagName;
}
