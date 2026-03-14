/**
 * Property-based tests for serialization round-trips
 * **Feature: web-vulnerability-scanner, Property 10, 12, 17: Serialization Round-Trips**
 */

import { describe, it, expect } from 'vitest';
import fc from 'fast-check';
import {
  serializePageAnalysis,
  deserializePageAnalysis,
  serializeVulnerabilityAnalysis,
  deserializeVulnerabilityAnalysis,
  serializeScanReport,
  deserializeScanReport,
  deepEqual,
} from './serialization.js';
import type { PageAnalysis, VulnerabilityAnalysis, VulnerabilityType } from '../llm/types.js';
import type { ScanReport, Severity } from '../reporter/types.js';

// Arbitrary generators for test data
const navigationElementArb = fc.record({
  selector: fc.string({ minLength: 1, maxLength: 50 }),
  text: fc.string({ maxLength: 100 }),
  likelyDestination: fc.option(fc.string({ maxLength: 100 })),
});

const inputPointArb = fc.record({
  selector: fc.string({ minLength: 1, maxLength: 50 }),
  type: fc.string({ minLength: 1, maxLength: 20 }),
  purpose: fc.string({ maxLength: 100 }),
  suggestedTestInputs: fc.array(fc.string({ maxLength: 50 }), { maxLength: 5 }),
});

const dynamicAreaArb = fc.record({
  selector: fc.string({ minLength: 1, maxLength: 50 }),
  triggerMechanism: fc.string({ maxLength: 50 }),
  loadCondition: fc.string({ maxLength: 50 }),
});

const suggestedActionArb = fc.record({
  action: fc.constantFrom('click', 'fill', 'scroll', 'wait') as fc.Arbitrary<'click' | 'fill' | 'scroll' | 'wait'>,
  target: fc.string({ minLength: 1, maxLength: 50 }),
  value: fc.option(fc.string({ maxLength: 50 })),
  reason: fc.string({ maxLength: 100 }),
});

const pageAnalysisArb: fc.Arbitrary<PageAnalysis> = fc.record({
  navigationElements: fc.array(navigationElementArb, { maxLength: 5 }),
  inputPoints: fc.array(inputPointArb, { maxLength: 5 }),
  dynamicAreas: fc.array(dynamicAreaArb, { maxLength: 3 }),
  suggestedActions: fc.array(suggestedActionArb, { maxLength: 5 }),
});

const vulnerabilityArb = fc.record({
  type: fc.constantFrom('xss', 'sqli', 'path_traversal', 'auth_bypass', 'sensitive_data', 'csrf') as fc.Arbitrary<VulnerabilityType>,
  location: fc.string({ minLength: 1, maxLength: 100 }),
  selector: fc.option(fc.string({ maxLength: 50 })),
  confidence: fc.double({ min: 0, max: 1, noNaN: true }),
  reasoning: fc.string({ maxLength: 200 }),
  suggestedPayloads: fc.option(fc.array(fc.string({ maxLength: 50 }), { maxLength: 3 })),
});

const vulnerabilityAnalysisArb: fc.Arbitrary<VulnerabilityAnalysis> = fc.record({
  potentialVulnerabilities: fc.array(vulnerabilityArb, { maxLength: 5 }),
  riskAssessment: fc.record({
    overallRisk: fc.constantFrom('critical', 'high', 'medium', 'low') as fc.Arbitrary<'critical' | 'high' | 'medium' | 'low'>,
    summary: fc.string({ maxLength: 200 }),
  }),
});

describe('Serialization - Property Tests', () => {
  /**
   * **Feature: web-vulnerability-scanner, Property 10: Page Analysis Round-Trip**
   * *For any* valid PageAnalysis object, serializing to JSON and deserializing back
   * SHALL produce an equivalent PageAnalysis object.
   * **Validates: Requirements 3.6, 3.7**
   */
  it('Property 10: Page Analysis Round-Trip', () => {
    fc.assert(
      fc.property(pageAnalysisArb, (original) => {
        const serialized = serializePageAnalysis(original);
        const deserialized = deserializePageAnalysis(serialized);

        // Check structure is preserved
        expect(deserialized.navigationElements.length).toBe(original.navigationElements.length);
        expect(deserialized.inputPoints.length).toBe(original.inputPoints.length);
        expect(deserialized.dynamicAreas.length).toBe(original.dynamicAreas.length);
        expect(deserialized.suggestedActions.length).toBe(original.suggestedActions.length);

        // Deep equality check
        expect(deepEqual(original, deserialized)).toBe(true);
      }),
      { numRuns: 100 }
    );
  });

  /**
   * **Feature: web-vulnerability-scanner, Property 12: Vulnerability Analysis Round-Trip**
   * *For any* valid VulnerabilityAnalysis object, serializing to JSON and deserializing back
   * SHALL produce an equivalent VulnerabilityAnalysis object.
   * **Validates: Requirements 5.6, 5.7**
   */
  it('Property 12: Vulnerability Analysis Round-Trip', () => {
    fc.assert(
      fc.property(vulnerabilityAnalysisArb, (original) => {
        const serialized = serializeVulnerabilityAnalysis(original);
        const deserialized = deserializeVulnerabilityAnalysis(serialized);

        // Check structure is preserved
        expect(deserialized.potentialVulnerabilities.length).toBe(original.potentialVulnerabilities.length);
        expect(deserialized.riskAssessment.overallRisk).toBe(original.riskAssessment.overallRisk);

        // Deep equality check
        expect(deepEqual(original, deserialized)).toBe(true);
      }),
      { numRuns: 100 }
    );
  });

  /**
   * **Feature: web-vulnerability-scanner, Property 17: Scan Report Round-Trip**
   * *For any* valid ScanReport object, serializing to JSON and deserializing back
   * SHALL produce an equivalent ScanReport object.
   * **Validates: Requirements 8.8, 8.9**
   */
  it('Property 17: Scan Report Round-Trip', () => {
    fc.assert(
      fc.property(
        fc.record({
          target: fc.webUrl({ validSchemes: ['https'] }),
          pagesScanned: fc.integer({ min: 0, max: 1000 }),
          duration: fc.integer({ min: 0, max: 3600000 }),
          llmModel: fc.string({ minLength: 1, maxLength: 30 }),
        }),
        fc.array(
          fc.record({
            id: fc.uuid(),
            type: fc.constantFrom('xss', 'sqli', 'path_traversal') as fc.Arbitrary<VulnerabilityType>,
            severity: fc.constantFrom('critical', 'high', 'medium', 'low', 'info') as fc.Arbitrary<Severity>,
            location: fc.string({ minLength: 1, maxLength: 100 }),
            description: fc.string({ maxLength: 200 }),
            confirmed: fc.boolean(),
            remediation: fc.string({ maxLength: 200 }),
          }),
          { maxLength: 5 }
        ),
        (meta, vulns) => {
          const now = new Date();
          const original: ScanReport = {
            metadata: {
              target: meta.target,
              startTime: now,
              endTime: new Date(now.getTime() + meta.duration),
              duration: meta.duration,
              pagesScanned: meta.pagesScanned,
              llmModel: meta.llmModel,
              config: {
                target: meta.target,
                crawl: { maxDepth: 3, maxPages: 100, timeout: 300000, concurrency: 5, respectRobotsTxt: true, waitForDynamic: true },
                llm: { provider: 'qwen', model: meta.llmModel, apiKey: 'test', maxTokens: 4096 },
                vision: { enabled: false, provider: 'qwen', model: '', apiKey: '', solveCaptcha: false },
                verification: { enableXSS: true, enableSQLi: true, enablePathTraversal: true, maxPayloadsPerPoint: 10 },
                output: { format: 'json', path: './report.json', includeScreenshots: false },
              },
            },
            siteMap: [],
            vulnerabilities: vulns,
            headerIssues: [],
            summary: {
              totalPages: meta.pagesScanned,
              totalVulnerabilities: vulns.length,
              confirmedVulnerabilities: vulns.filter((v) => v.confirmed).length,
              bySeverity: { critical: 0, high: 0, medium: 0, low: 0, info: 0 },
              byType: {},
            },
          };

          const serialized = serializeScanReport(original);
          const deserialized = deserializeScanReport(serialized);

          // Check key fields are preserved
          expect(deserialized.metadata.target).toBe(original.metadata.target);
          expect(deserialized.metadata.pagesScanned).toBe(original.metadata.pagesScanned);
          expect(deserialized.metadata.llmModel).toBe(original.metadata.llmModel);
          expect(deserialized.vulnerabilities.length).toBe(original.vulnerabilities.length);

          // Check dates are properly restored
          expect(deserialized.metadata.startTime instanceof Date).toBe(true);
          expect(deserialized.metadata.endTime instanceof Date).toBe(true);
        }
      ),
      { numRuns: 100 }
    );
  });
});

describe('Serialization - Unit Tests', () => {
  it('should handle empty PageAnalysis', () => {
    const empty: PageAnalysis = {
      navigationElements: [],
      inputPoints: [],
      dynamicAreas: [],
      suggestedActions: [],
    };

    const serialized = serializePageAnalysis(empty);
    const deserialized = deserializePageAnalysis(serialized);

    expect(deepEqual(empty, deserialized)).toBe(true);
  });

  it('should handle empty VulnerabilityAnalysis', () => {
    const empty: VulnerabilityAnalysis = {
      potentialVulnerabilities: [],
      riskAssessment: { overallRisk: 'low', summary: '' },
    };

    const serialized = serializeVulnerabilityAnalysis(empty);
    const deserialized = deserializeVulnerabilityAnalysis(serialized);

    expect(deepEqual(empty, deserialized)).toBe(true);
  });

  it('should preserve Date objects in ScanReport', () => {
    const startTime = new Date('2024-01-15T10:00:00Z');
    const endTime = new Date('2024-01-15T10:05:00Z');

    const report: ScanReport = {
      metadata: {
        target: 'https://example.com',
        startTime,
        endTime,
        duration: 300000,
        pagesScanned: 10,
        llmModel: 'qwen-turbo',
        config: {
          target: 'https://example.com',
          crawl: { maxDepth: 3, maxPages: 100, timeout: 300000, concurrency: 5, respectRobotsTxt: true, waitForDynamic: true },
          llm: { provider: 'qwen', model: 'qwen-turbo', apiKey: '', maxTokens: 4096 },
          vision: { enabled: false, provider: 'qwen', model: '', apiKey: '', solveCaptcha: false },
          verification: { enableXSS: true, enableSQLi: true, enablePathTraversal: true, maxPayloadsPerPoint: 10 },
          output: { format: 'json', path: '', includeScreenshots: false },
        },
      },
      siteMap: [],
      vulnerabilities: [],
      headerIssues: [],
      summary: { totalPages: 10, totalVulnerabilities: 0, confirmedVulnerabilities: 0, bySeverity: { critical: 0, high: 0, medium: 0, low: 0, info: 0 }, byType: {} },
    };

    const serialized = serializeScanReport(report);
    const deserialized = deserializeScanReport(serialized);

    expect(deserialized.metadata.startTime.getTime()).toBe(startTime.getTime());
    expect(deserialized.metadata.endTime.getTime()).toBe(endTime.getTime());
  });
});
