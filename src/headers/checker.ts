// Security header checking module

import type { HeaderCheckResult, Severity, SecurityHeader } from './types.js';

/**
 * Security headers to check with their recommendations
 */
const SECURITY_HEADERS: Array<{
  header: SecurityHeader;
  severity: Severity;
  recommendation: string;
}> = [
  {
    header: 'Content-Security-Policy',
    severity: 'medium',
    recommendation: "Add Content-Security-Policy header to prevent XSS attacks. Example: Content-Security-Policy: default-src 'self'",
  },
  {
    header: 'X-Frame-Options',
    severity: 'medium',
    recommendation: 'Add X-Frame-Options header to prevent clickjacking. Example: X-Frame-Options: DENY or SAMEORIGIN',
  },
  {
    header: 'X-Content-Type-Options',
    severity: 'low',
    recommendation: 'Add X-Content-Type-Options header to prevent MIME sniffing. Example: X-Content-Type-Options: nosniff',
  },
  {
    header: 'Strict-Transport-Security',
    severity: 'high',
    recommendation: 'Add Strict-Transport-Security header to enforce HTTPS. Example: Strict-Transport-Security: max-age=31536000; includeSubDomains',
  },
  {
    header: 'X-XSS-Protection',
    severity: 'low',
    recommendation: 'Add X-XSS-Protection header for legacy browser XSS protection. Example: X-XSS-Protection: 1; mode=block',
  },
  {
    header: 'Referrer-Policy',
    severity: 'low',
    recommendation: 'Add Referrer-Policy header to control referrer information. Example: Referrer-Policy: strict-origin-when-cross-origin',
  },
];

/**
 * Check HTTP response headers for security issues
 */
export function checkHeaders(headers: Record<string, string>): HeaderCheckResult[] {
  const results: HeaderCheckResult[] = [];

  // Normalize header names to lowercase for comparison
  const normalizedHeaders: Record<string, string> = {};
  for (const [key, value] of Object.entries(headers)) {
    normalizedHeaders[key.toLowerCase()] = value;
  }

  for (const secHeader of SECURITY_HEADERS) {
    const headerLower = secHeader.header.toLowerCase();
    const present = headerLower in normalizedHeaders;

    results.push({
      header: secHeader.header,
      present,
      value: present ? normalizedHeaders[headerLower] : undefined,
      recommendation: present ? '' : secHeader.recommendation,
      severity: present ? 'info' : secHeader.severity,
    });
  }

  return results;
}

/**
 * Get only missing security headers
 */
export function getMissingHeaders(headers: Record<string, string>): HeaderCheckResult[] {
  return checkHeaders(headers).filter((result) => !result.present);
}

/**
 * Check if all required security headers are present
 */
export function hasAllSecurityHeaders(headers: Record<string, string>): boolean {
  const results = checkHeaders(headers);
  return results.every((result) => result.present);
}

/**
 * Get security score based on headers (0-100)
 */
export function getSecurityScore(headers: Record<string, string>): number {
  const results = checkHeaders(headers);
  const presentCount = results.filter((r) => r.present).length;
  return Math.round((presentCount / results.length) * 100);
}
