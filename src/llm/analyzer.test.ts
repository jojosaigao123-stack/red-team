/**
 * Property-based tests for LLM analyzer validation
 * **Feature: web-vulnerability-scanner, Property 11: Vulnerability Confidence Score Validity**
 */

import { describe, it, expect } from 'vitest';
import fc from 'fast-check';
import type { VulnerabilityAnalysis, PotentialVulnerability, VulnerabilityType } from './types.js';

// Helper to validate and normalize vulnerability analysis (same logic as analyzer)
function validateVulnerabilityAnalysis(result: VulnerabilityAnalysis): VulnerabilityAnalysis {
  const validTypes: VulnerabilityType[] = [
    'xss', 'sqli', 'path_traversal', 'auth_bypass', 'sensitive_data', 'csrf', 'header_missing'
  ];

  const vulnerabilities = Array.isArray(result.potentialVulnerabilities)
    ? result.potentialVulnerabilities.map((v) => {
        const type = validTypes.includes(v.type) ? v.type : 'xss';
        const confidence = Math.max(0, Math.min(1, Number(v.confidence) || 0));
        return { ...v, type, confidence };
      })
    : [];

  // Sort by confidence descending
  vulnerabilities.sort((a, b) => b.confidence - a.confidence);

  const validRisks = ['critical', 'high', 'medium', 'low'] as const;
  const overallRisk = result.riskAssessment && 
    validRisks.includes(result.riskAssessment.overallRisk as typeof validRisks[number])
    ? result.riskAssessment.overallRisk
    : 'low';

  return {
    potentialVulnerabilities: vulnerabilities,
    riskAssessment: {
      overallRisk,
      summary: result.riskAssessment?.summary || '',
    },
  };
}

describe('Vulnerability Analysis - Property Tests', () => {
  /**
   * **Feature: web-vulnerability-scanner, Property 11: Vulnerability Confidence Score Validity**
   * *For any* VulnerabilityAnalysis output, all confidence scores SHALL be between 0 and 1 inclusive,
   * and the list SHALL be sorted by confidence in descending order.
   * **Validates: Requirements 5.5**
   */
  it('Property 11: Confidence scores are valid and sorted', () => {
    fc.assert(
      fc.property(
        fc.array(
          fc.record({
            type: fc.constantFrom('xss', 'sqli', 'path_traversal', 'auth_bypass', 'sensitive_data', 'csrf') as fc.Arbitrary<VulnerabilityType>,
            location: fc.string({ minLength: 1, maxLength: 50 }),
            confidence: fc.double({ min: -1, max: 2 }), // Include invalid values to test clamping
            reasoning: fc.string({ minLength: 1, maxLength: 100 }),
          }),
          { minLength: 0, maxLength: 10 }
        ),
        fc.constantFrom('critical', 'high', 'medium', 'low'),
        (vulns, risk) => {
          const input: VulnerabilityAnalysis = {
            potentialVulnerabilities: vulns as PotentialVulnerability[],
            riskAssessment: { overallRisk: risk, summary: 'Test' },
          };

          const validated = validateVulnerabilityAnalysis(input);

          // All confidence scores should be between 0 and 1
          for (const vuln of validated.potentialVulnerabilities) {
            expect(vuln.confidence).toBeGreaterThanOrEqual(0);
            expect(vuln.confidence).toBeLessThanOrEqual(1);
          }

          // Should be sorted by confidence descending
          for (let i = 1; i < validated.potentialVulnerabilities.length; i++) {
            expect(validated.potentialVulnerabilities[i - 1].confidence)
              .toBeGreaterThanOrEqual(validated.potentialVulnerabilities[i].confidence);
          }
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 11 extended: Invalid confidence values are clamped
   */
  it('Property 11 extended: Invalid confidence values are clamped to 0-1', () => {
    fc.assert(
      fc.property(
        fc.double({ min: -100, max: 100 }),
        (rawConfidence) => {
          const input: VulnerabilityAnalysis = {
            potentialVulnerabilities: [{
              type: 'xss',
              location: '/test',
              confidence: rawConfidence,
              reasoning: 'test',
            }],
            riskAssessment: { overallRisk: 'low', summary: '' },
          };

          const validated = validateVulnerabilityAnalysis(input);
          const confidence = validated.potentialVulnerabilities[0]?.confidence;

          if (confidence !== undefined) {
            expect(confidence).toBeGreaterThanOrEqual(0);
            expect(confidence).toBeLessThanOrEqual(1);

            // Verify clamping logic
            if (rawConfidence < 0) {
              expect(confidence).toBe(0);
            } else if (rawConfidence > 1) {
              expect(confidence).toBe(1);
            } else if (!isNaN(rawConfidence)) {
              expect(confidence).toBeCloseTo(rawConfidence, 10);
            }
          }
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 11 extended: Invalid vulnerability types default to valid type
   */
  it('Property 11 extended: Invalid vulnerability types are normalized', () => {
    const validTypes: VulnerabilityType[] = [
      'xss', 'sqli', 'path_traversal', 'auth_bypass', 'sensitive_data', 'csrf', 'header_missing'
    ];

    fc.assert(
      fc.property(
        fc.string({ minLength: 1, maxLength: 20 }),
        (randomType) => {
          const input: VulnerabilityAnalysis = {
            potentialVulnerabilities: [{
              type: randomType as VulnerabilityType,
              location: '/test',
              confidence: 0.5,
              reasoning: 'test',
            }],
            riskAssessment: { overallRisk: 'low', summary: '' },
          };

          const validated = validateVulnerabilityAnalysis(input);
          const type = validated.potentialVulnerabilities[0]?.type;

          if (type !== undefined) {
            expect(validTypes).toContain(type);
          }
        }
      ),
      { numRuns: 100 }
    );
  });
});

describe('Vulnerability Analysis - Unit Tests', () => {
  it('should handle empty vulnerability list', () => {
    const input: VulnerabilityAnalysis = {
      potentialVulnerabilities: [],
      riskAssessment: { overallRisk: 'low', summary: 'No issues found' },
    };

    const validated = validateVulnerabilityAnalysis(input);
    expect(validated.potentialVulnerabilities).toHaveLength(0);
    expect(validated.riskAssessment.overallRisk).toBe('low');
  });

  it('should sort vulnerabilities by confidence descending', () => {
    const input: VulnerabilityAnalysis = {
      potentialVulnerabilities: [
        { type: 'xss', location: '/a', confidence: 0.3, reasoning: 'low' },
        { type: 'sqli', location: '/b', confidence: 0.9, reasoning: 'high' },
        { type: 'csrf', location: '/c', confidence: 0.6, reasoning: 'medium' },
      ],
      riskAssessment: { overallRisk: 'high', summary: 'Multiple issues' },
    };

    const validated = validateVulnerabilityAnalysis(input);
    
    expect(validated.potentialVulnerabilities[0].confidence).toBe(0.9);
    expect(validated.potentialVulnerabilities[1].confidence).toBe(0.6);
    expect(validated.potentialVulnerabilities[2].confidence).toBe(0.3);
  });

  it('should normalize invalid risk assessment', () => {
    const input: VulnerabilityAnalysis = {
      potentialVulnerabilities: [],
      riskAssessment: { overallRisk: 'invalid' as 'low', summary: '' },
    };

    const validated = validateVulnerabilityAnalysis(input);
    expect(validated.riskAssessment.overallRisk).toBe('low');
  });
});
