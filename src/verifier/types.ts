// Verifier types for vulnerability verification

import type { PotentialVulnerability } from '../llm/types.js';

export interface VerificationResult {
  vulnerability: PotentialVulnerability;
  confirmed: boolean;
  evidence?: Evidence;
  testedPayloads: TestedPayload[];
}

export interface Evidence {
  payload: string;
  request: string;
  response: string;
  screenshot?: Buffer;
  explanation: string;
}

export interface TestedPayload {
  payload: string;
  success: boolean;
  response?: string;
}
