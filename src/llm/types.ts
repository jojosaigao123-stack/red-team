// LLM analysis types

export interface PageAnalysis {
  navigationElements: NavigationElement[];
  inputPoints: InputPoint[];
  dynamicAreas: DynamicArea[];
  suggestedActions: SuggestedAction[];
}

export interface NavigationElement {
  selector: string;
  text: string;
  likelyDestination?: string;
}

export interface InputPoint {
  selector: string;
  type: string;
  purpose: string;
  suggestedTestInputs: string[];
}

export interface DynamicArea {
  selector: string;
  triggerMechanism: string;
  loadCondition: string;
}

export interface SuggestedAction {
  action: 'click' | 'fill' | 'scroll' | 'wait';
  target: string;
  value?: string;
  reason: string;
}

export interface VulnerabilityAnalysis {
  potentialVulnerabilities: PotentialVulnerability[];
  riskAssessment: RiskAssessment;
}

export interface PotentialVulnerability {
  type: VulnerabilityType;
  location: string;
  selector?: string;
  confidence: number;
  reasoning: string;
  suggestedPayloads?: string[];
}

export type VulnerabilityType =
  | 'xss'
  | 'sqli'
  | 'path_traversal'
  | 'auth_bypass'
  | 'sensitive_data'
  | 'csrf'
  | 'header_missing';

export interface RiskAssessment {
  overallRisk: 'critical' | 'high' | 'medium' | 'low';
  summary: string;
}
