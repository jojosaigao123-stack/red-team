// XSS vulnerability verifier

import type { PotentialVulnerability } from '../llm/types.js';
import type { VerificationResult, Evidence, TestedPayload } from './types.js';

// Common XSS payloads
const XSS_PAYLOADS = [
  '<script>alert(1)</script>',
  '<img src=x onerror=alert(1)>',
  '<svg onload=alert(1)>',
  '"><script>alert(1)</script>',
  "'-alert(1)-'",
  '<body onload=alert(1)>',
  '<iframe src="javascript:alert(1)">',
  '<input onfocus=alert(1) autofocus>',
];

// Detection patterns for reflected XSS
const XSS_DETECTION_PATTERNS = [
  /<script[^>]*>.*?alert\s*\(/i,
  /onerror\s*=\s*["']?alert/i,
  /onload\s*=\s*["']?alert/i,
  /onfocus\s*=\s*["']?alert/i,
  /javascript:\s*alert/i,
];

export interface XSSTestOptions {
  maxPayloads?: number;
  timeout?: number;
}

/**
 * Test for reflected XSS vulnerability
 */
export async function testReflectedXSS(
  url: string,
  paramName: string,
  options?: XSSTestOptions
): Promise<VerificationResult> {
  const maxPayloads = options?.maxPayloads || 5;
  const testedPayloads: TestedPayload[] = [];
  let confirmed = false;
  let evidence: Evidence | undefined;

  const payloadsToTest = XSS_PAYLOADS.slice(0, maxPayloads);

  for (const payload of payloadsToTest) {
    try {
      const testUrl = buildTestUrl(url, paramName, payload);
      const response = await fetchWithTimeout(testUrl, options?.timeout || 10000);
      const responseText = await response.text();

      const isReflected = checkXSSReflection(responseText, payload);

      testedPayloads.push({
        payload,
        success: isReflected,
        response: responseText.substring(0, 500),
      });

      if (isReflected && !confirmed) {
        confirmed = true;
        evidence = {
          payload,
          request: `GET ${testUrl}`,
          response: responseText.substring(0, 1000),
          explanation: `XSS payload "${payload}" was reflected in the response without proper encoding`,
        };
      }
    } catch (error) {
      testedPayloads.push({
        payload,
        success: false,
        response: `Error: ${(error as Error).message}`,
      });
    }
  }

  return {
    vulnerability: createXSSVulnerability(url, paramName),
    confirmed,
    evidence,
    testedPayloads,
  };
}

/**
 * Check if XSS payload is reflected in response
 */
function checkXSSReflection(response: string, payload: string): boolean {
  // Check if payload appears in response
  if (!response.includes(payload)) {
    return false;
  }

  // Check against detection patterns
  for (const pattern of XSS_DETECTION_PATTERNS) {
    if (pattern.test(response)) {
      return true;
    }
  }

  return false;
}

/**
 * Build test URL with payload
 */
function buildTestUrl(baseUrl: string, paramName: string, payload: string): string {
  const url = new URL(baseUrl);
  url.searchParams.set(paramName, payload);
  return url.toString();
}

/**
 * Create XSS vulnerability object
 */
function createXSSVulnerability(url: string, paramName: string): PotentialVulnerability {
  return {
    type: 'xss',
    location: url,
    selector: `param:${paramName}`,
    confidence: 0.5,
    reasoning: `Parameter ${paramName} may be vulnerable to XSS`,
  };
}

/**
 * Fetch with timeout
 */
async function fetchWithTimeout(url: string, timeout: number): Promise<Response> {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeout);

  try {
    return await fetch(url, { signal: controller.signal });
  } finally {
    clearTimeout(timeoutId);
  }
}

export { XSS_PAYLOADS, XSS_DETECTION_PATTERNS };
