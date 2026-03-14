// URL parsing and validation utilities

export interface ParsedURL {
  protocol: string;
  hostname: string;
  port?: number;
  pathname: string;
  search: string;
  hash: string;
  isValid: boolean;
  normalized: string;
}

export function parseURL(input: string): ParsedURL {
  const result: ParsedURL = {
    protocol: '',
    hostname: '',
    port: undefined,
    pathname: '',
    search: '',
    hash: '',
    isValid: false,
    normalized: '',
  };

  try {
    const normalized = normalizeURL(input);
    const url = new URL(normalized);

    result.protocol = url.protocol.replace(':', '');
    result.hostname = url.hostname;
    result.port = url.port ? parseInt(url.port, 10) : undefined;
    result.pathname = url.pathname;
    result.search = url.search;
    result.hash = url.hash;
    result.normalized = url.href;
    result.isValid = isValidURL(normalized);
  } catch {
    result.isValid = false;
  }

  return result;
}

export function normalizeURL(url: string): string {
  const trimmed = url.trim();
  if (!trimmed) return trimmed;

  // Check if URL already has a protocol (any protocol)
  if (/^[a-zA-Z][a-zA-Z0-9+.-]*:\/\//i.test(trimmed)) {
    return trimmed;
  }
  
  // Only prepend https:// if no protocol is present
  return `https://${trimmed}`;
}

export function isValidURL(url: string): boolean {
  try {
    const parsed = new URL(url);
    if (!['http:', 'https:'].includes(parsed.protocol)) {
      return false;
    }
    if (!parsed.hostname || parsed.hostname.length === 0) {
      return false;
    }
    return true;
  } catch {
    return false;
  }
}

export function isSameOrigin(url1: string, url2: string): boolean {
  try {
    const parsed1 = new URL(normalizeURL(url1));
    const parsed2 = new URL(normalizeURL(url2));
    return parsed1.origin === parsed2.origin;
  } catch {
    return false;
  }
}

export function extractParams(url: string): Map<string, string> {
  const params = new Map<string, string>();
  try {
    const parsed = new URL(normalizeURL(url));
    parsed.searchParams.forEach((value, key) => {
      params.set(key, value);
    });
  } catch {
    // Invalid URL, return empty map
  }
  return params;
}
