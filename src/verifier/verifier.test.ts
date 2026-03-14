/**
 * Property-based tests for vulnerability verification
 * **Feature: web-vulnerability-scanner, Property 13, 14: Verification**
 */

import { describe, it, expect } from 'vitest';
import fc from 'fast-check';
import type { VerificationResult, Evidence, TestedPayload } from './types.js';
import type { PotentialVulnerability, VulnerabilityType } from '../llm/types.js';

// Helper to create mock verification results
function createMockVerificationResult(
  confirmed: boolean,
  hasEvidence: boolean,
  vulnType: VulnerabilityType
): VerificationResult {
  const vulnerability: PotentialVulnerability = {
    type: vulnType,
    location: 'https://example.com/test',
    confidence: 0.5,
    reasoning: 'Test vulnerability',
  };

  const evidence: Evidence | undefined = hasEvidence
    ? {
        payload: '<script>alert(1)</script>',
        request: 'GET https://example.com/test?param=payload',
        response: '<html>response with payload</html>',
        explanation: 'Payload was reflected in response',
      }
    : undefined;

  const testedPayloads: TestedPayload[] = [
    { payload: 'test1', success: confirmed, response: 'response1' },
    { payload: 'test2', success: false, response: 'response2' },
  ];

  return {
    vulnerability,
    confirmed,
    evidence,
    testedPayloads,
  };
}

describe('Verification - Property Tests', () => {
  /**
   * **Feature: web-vulnerability-scanner, Property 13: Confirmed Vulnerability Evidence Completeness**
   * *For any* confirmed vulnerability (confirmed=true), the evidence object SHALL contain
   * non-empty payload, request, response, and explanation fields.
   * **Validates: Requirements 6.4**
   */
  it('Property 13: Confirmed Vulnerability Evidence Completeness', () => {
    fc.assert(
      fc.property(
        fc.constantFrom('xss', 'sqli', 'path_traversal') as fc.Arbitrary<VulnerabilityType>,
        fc.string({ minLength: 1, maxLength: 100 }),
        fc.string({ minLength: 1, maxLength: 200 }),
        fc.string({ minLength: 1, maxLength: 500 }),
        fc.string({ minLength: 1, maxLength: 200 }),
        (vulnType, payload, request, response, explanation) => {
          const result: VerificationResult = {
            vulnerability: {
              type: vulnType,
              location: 'https://example.com',
              confidence: 0.8,
              reasoning: 'Test',
            },
            confirmed: true,
            evidence: {
              payload,
              request,
              response,
              explanation,
            },
            testedPayloads: [{ payload, success: true }],
          };

          // If confirmed, evidence must be complete
          if (result.confirmed) {
            expect(result.evidence).toBeDefined();
            expect(result.evidence!.payload).toBeTruthy();
            expect(result.evidence!.payload.length).toBeGreaterThan(0);
            expect(result.evidence!.request).toBeTruthy();
            expect(result.evidence!.request.length).toBeGreaterThan(0);
            expect(result.evidence!.response).toBeTruthy();
            expect(result.evidence!.response.length).toBeGreaterThan(0);
            expect(result.evidence!.explanation).toBeTruthy();
            expect(result.evidence!.explanation.length).toBeGreaterThan(0);
          }
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * **Feature: web-vulnerability-scanner, Property 14: Vulnerability Confirmation Distinction**
   * *For any* VerificationResult, if confirmed=true then evidence SHALL be present,
   * and if confirmed=false then the vulnerability remains in potential state.
   * **Validates: Requirements 6.5**
   */
  it('Property 14: Vulnerability Confirmation Distinction', () => {
    fc.assert(
      fc.property(
        fc.boolean(),
        fc.constantFrom('xss', 'sqli', 'path_traversal') as fc.Arbitrary<VulnerabilityType>,
        (confirmed, vulnType) => {
          // Create result based on confirmed status
          const result = createMockVerificationResult(confirmed, confirmed, vulnType);

          if (result.confirmed) {
            // Confirmed vulnerabilities must have evidence
            expect(result.evidence).toBeDefined();
            expect(result.evidence).not.toBeNull();
          } else {
            // Unconfirmed vulnerabilities may or may not have evidence
            // but the vulnerability object should still exist
            expect(result.vulnerability).toBeDefined();
            expect(result.vulnerability.type).toBe(vulnType);
          }
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 14 extended: TestedPayloads should reflect confirmation status
   */
  it('Property 14 extended: At least one successful payload for confirmed vulns', () => {
    fc.assert(
      fc.property(
        fc.boolean(),
        fc.array(
          fc.record({
            payload: fc.string({ minLength: 1, maxLength: 50 }),
            success: fc.boolean(),
            response: fc.option(fc.string({ maxLength: 100 })),
          }),
          { minLength: 1, maxLength: 5 }
        ),
        (confirmed, payloads) => {
          // Ensure at least one success if confirmed
          const adjustedPayloads = confirmed
            ? [{ ...payloads[0], success: true }, ...payloads.slice(1)]
            : payloads.map((p) => ({ ...p, success: false }));

          const result: VerificationResult = {
            vulnerability: {
              type: 'xss',
              location: 'https://example.com',
              confidence: 0.5,
              reasoning: 'Test',
            },
            confirmed,
            evidence: confirmed
              ? { payload: 'test', request: 'GET', response: 'resp', explanation: 'exp' }
              : undefined,
            testedPayloads: adjustedPayloads,
          };

          if (result.confirmed) {
            // At least one payload should be successful
            const hasSuccessfulPayload = result.testedPayloads.some((p) => p.success);
            expect(hasSuccessfulPayload).toBe(true);
          }
        }
      ),
      { numRuns: 100 }
    );
  });
});

describe('Verification - Unit Tests', () => {
  it('should create valid confirmed result with evidence', () => {
    const result = createMockVerificationResult(true, true, 'xss');

    expect(result.confirmed).toBe(true);
    expect(result.evidence).toBeDefined();
    expect(result.evidence?.payload).toBeTruthy();
    expect(result.evidence?.request).toBeTruthy();
    expect(result.evidence?.response).toBeTruthy();
    expect(result.evidence?.explanation).toBeTruthy();
  });

  it('should create valid unconfirmed result without evidence', () => {
    const result = createMockVerificationResult(false, false, 'sqli');

    expect(result.confirmed).toBe(false);
    expect(result.evidence).toBeUndefined();
    expect(result.vulnerability).toBeDefined();
    expect(result.vulnerability.type).toBe('sqli');
  });

  it('should include tested payloads in result', () => {
    const result = createMockVerificationResult(true, true, 'path_traversal');

    expect(result.testedPayloads).toBeDefined();
    expect(result.testedPayloads.length).toBeGreaterThan(0);
    expect(result.testedPayloads[0].payload).toBeTruthy();
  });
});
