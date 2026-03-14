// LLM-based page and vulnerability analyzer

import type { CrawledPage } from '../crawler/types.js';
import type {
  PageAnalysis,
  VulnerabilityAnalysis,
  PotentialVulnerability,
  NavigationElement,
  InputPoint,
  DynamicArea,
  SuggestedAction,
  RiskAssessment,
  VulnerabilityType,
} from './types.js';
import { QwenClient } from './client.js';

const PAGE_ANALYSIS_SYSTEM_PROMPT = `You are a web security expert analyzing HTML pages.
Analyze the provided HTML and identify:
1. Navigation elements (links, buttons that navigate)
2. Input points (forms, search boxes, login fields)
3. Dynamic content areas (AJAX-loaded sections)
4. Suggested actions to explore the page

Respond with valid JSON matching this structure:
{
  "navigationElements": [{"selector": "string", "text": "string", "likelyDestination": "string"}],
  "inputPoints": [{"selector": "string", "type": "string", "purpose": "string", "suggestedTestInputs": ["string"]}],
  "dynamicAreas": [{"selector": "string", "triggerMechanism": "string", "loadCondition": "string"}],
  "suggestedActions": [{"action": "click|fill|scroll|wait", "target": "string", "value": "string", "reason": "string"}]
}`;

const VULNERABILITY_ANALYSIS_SYSTEM_PROMPT = `You are a web security expert identifying potential vulnerabilities.
Analyze the provided page data and identify potential security issues:
1. XSS vulnerabilities in input fields
2. SQL injection points
3. Path traversal risks
4. Authentication/authorization weaknesses
5. Sensitive data exposure
6. CSRF vulnerabilities

For each vulnerability, provide:
- Type (xss, sqli, path_traversal, auth_bypass, sensitive_data, csrf)
- Location (URL or element selector)
- Confidence score (0-1)
- Reasoning
- Suggested test payloads

Respond with valid JSON matching this structure:
{
  "potentialVulnerabilities": [
    {
      "type": "xss|sqli|path_traversal|auth_bypass|sensitive_data|csrf",
      "location": "string",
      "selector": "string",
      "confidence": 0.0-1.0,
      "reasoning": "string",
      "suggestedPayloads": ["string"]
    }
  ],
  "riskAssessment": {
    "overallRisk": "critical|high|medium|low",
    "summary": "string"
  }
}`;

/**
 * LLM-based page analyzer
 */
export class LLMAnalyzer {
  private client: QwenClient;

  constructor(client: QwenClient) {
    this.client = client;
  }

  /**
   * Analyze page structure to identify navigation and interaction points
   */
  async analyzePageStructure(page: CrawledPage): Promise<PageAnalysis> {
    const prompt = this.buildPageAnalysisPrompt(page);

    try {
      const result = await this.client.completeJSON<PageAnalysis>(prompt, PAGE_ANALYSIS_SYSTEM_PROMPT);
      return this.validatePageAnalysis(result);
    } catch (error) {
      // Return empty analysis on error
      console.error('Page analysis failed:', error);
      return {
        navigationElements: [],
        inputPoints: [],
        dynamicAreas: [],
        suggestedActions: [],
      };
    }
  }

  /**
   * Analyze page for potential vulnerabilities
   */
  async analyzeVulnerabilities(page: CrawledPage): Promise<VulnerabilityAnalysis> {
    const prompt = this.buildVulnerabilityPrompt(page);

    try {
      const result = await this.client.completeJSON<VulnerabilityAnalysis>(
        prompt,
        VULNERABILITY_ANALYSIS_SYSTEM_PROMPT
      );
      return this.validateVulnerabilityAnalysis(result);
    } catch (error) {
      console.error('Vulnerability analysis failed:', error);
      return {
        potentialVulnerabilities: [],
        riskAssessment: {
          overallRisk: 'low',
          summary: 'Analysis failed',
        },
      };
    }
  }

  private buildPageAnalysisPrompt(page: CrawledPage): string {
    // Truncate HTML if too long
    const maxHtmlLength = 10000;
    const html = page.html.length > maxHtmlLength 
      ? page.html.substring(0, maxHtmlLength) + '...[truncated]'
      : page.html;

    return `Analyze this webpage:
URL: ${page.url}
Forms found: ${page.forms.length}
Links found: ${page.links.length}

HTML Content:
${html}

Identify navigation elements, input points, dynamic areas, and suggest actions to explore.`;
  }

  private buildVulnerabilityPrompt(page: CrawledPage): string {
    const formsInfo = page.forms.map((f) => ({
      action: f.action,
      method: f.method,
      inputs: f.inputs.map((i) => ({ name: i.name, type: i.type })),
    }));

    return `Analyze this webpage for security vulnerabilities:
URL: ${page.url}
Forms: ${JSON.stringify(formsInfo, null, 2)}
Endpoints: ${JSON.stringify(page.endpoints, null, 2)}
Links: ${page.links.slice(0, 20).join('\n')}

Identify potential XSS, SQL injection, path traversal, and other vulnerabilities.`;
  }

  private validatePageAnalysis(result: PageAnalysis): PageAnalysis {
    return {
      navigationElements: Array.isArray(result.navigationElements)
        ? result.navigationElements.map(this.validateNavigationElement)
        : [],
      inputPoints: Array.isArray(result.inputPoints)
        ? result.inputPoints.map(this.validateInputPoint)
        : [],
      dynamicAreas: Array.isArray(result.dynamicAreas)
        ? result.dynamicAreas.map(this.validateDynamicArea)
        : [],
      suggestedActions: Array.isArray(result.suggestedActions)
        ? result.suggestedActions.map(this.validateSuggestedAction)
        : [],
    };
  }

  private validateNavigationElement(el: NavigationElement): NavigationElement {
    return {
      selector: String(el.selector || ''),
      text: String(el.text || ''),
      likelyDestination: el.likelyDestination ? String(el.likelyDestination) : undefined,
    };
  }

  private validateInputPoint(ip: InputPoint): InputPoint {
    return {
      selector: String(ip.selector || ''),
      type: String(ip.type || ''),
      purpose: String(ip.purpose || ''),
      suggestedTestInputs: Array.isArray(ip.suggestedTestInputs)
        ? ip.suggestedTestInputs.map(String)
        : [],
    };
  }

  private validateDynamicArea(da: DynamicArea): DynamicArea {
    return {
      selector: String(da.selector || ''),
      triggerMechanism: String(da.triggerMechanism || ''),
      loadCondition: String(da.loadCondition || ''),
    };
  }

  private validateSuggestedAction(sa: SuggestedAction): SuggestedAction {
    const validActions = ['click', 'fill', 'scroll', 'wait'] as const;
    const action = validActions.includes(sa.action as typeof validActions[number])
      ? sa.action
      : 'click';

    return {
      action,
      target: String(sa.target || ''),
      value: sa.value ? String(sa.value) : undefined,
      reason: String(sa.reason || ''),
    };
  }

  private validateVulnerabilityAnalysis(result: VulnerabilityAnalysis): VulnerabilityAnalysis {
    const vulnerabilities = Array.isArray(result.potentialVulnerabilities)
      ? result.potentialVulnerabilities.map(this.validateVulnerability)
      : [];

    // Sort by confidence descending
    vulnerabilities.sort((a, b) => b.confidence - a.confidence);

    return {
      potentialVulnerabilities: vulnerabilities,
      riskAssessment: this.validateRiskAssessment(result.riskAssessment),
    };
  }

  private validateVulnerability(v: PotentialVulnerability): PotentialVulnerability {
    const validTypes: VulnerabilityType[] = [
      'xss', 'sqli', 'path_traversal', 'auth_bypass', 'sensitive_data', 'csrf', 'header_missing'
    ];
    const type = validTypes.includes(v.type) ? v.type : 'xss';

    // Clamp confidence to 0-1
    const confidence = Math.max(0, Math.min(1, Number(v.confidence) || 0));

    return {
      type,
      location: String(v.location || ''),
      selector: v.selector ? String(v.selector) : undefined,
      confidence,
      reasoning: String(v.reasoning || ''),
      suggestedPayloads: Array.isArray(v.suggestedPayloads)
        ? v.suggestedPayloads.map(String)
        : undefined,
    };
  }

  private validateRiskAssessment(ra: RiskAssessment | undefined): RiskAssessment {
    const validRisks = ['critical', 'high', 'medium', 'low'] as const;
    const overallRisk = ra && validRisks.includes(ra.overallRisk as typeof validRisks[number])
      ? ra.overallRisk
      : 'low';

    return {
      overallRisk,
      summary: ra?.summary ? String(ra.summary) : '',
    };
  }
}

/**
 * Create an LLM analyzer
 */
export function createAnalyzer(client: QwenClient): LLMAnalyzer {
  return new LLMAnalyzer(client);
}
