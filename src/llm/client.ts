// Qwen LLM API client

import type { LLMConfig } from '../config/types.js';

export interface ChatMessage {
  role: 'system' | 'user' | 'assistant';
  content: string;
}

export interface ChatCompletionResponse {
  id: string;
  choices: Array<{
    message: ChatMessage;
    finish_reason: string;
  }>;
  usage: {
    prompt_tokens: number;
    completion_tokens: number;
    total_tokens: number;
  };
}

export interface LLMClientOptions {
  maxRetries?: number;
  retryDelay?: number;
  timeout?: number;
}

const DEFAULT_OPTIONS: Required<LLMClientOptions> = {
  maxRetries: 3,
  retryDelay: 1000,
  timeout: 60000,
};

/**
 * Qwen LLM API Client
 */
export class QwenClient {
  private config: LLMConfig;
  private options: Required<LLMClientOptions>;
  private baseUrl: string;

  constructor(config: LLMConfig, options?: LLMClientOptions) {
    this.config = config;
    this.options = { ...DEFAULT_OPTIONS, ...options };
    this.baseUrl = config.baseUrl || 'https://dashscope.aliyuncs.com/compatible-mode/v1';
  }

  /**
   * Send a chat completion request
   */
  async chat(messages: ChatMessage[]): Promise<ChatCompletionResponse> {
    let lastError: Error | null = null;

    for (let attempt = 0; attempt < this.options.maxRetries; attempt++) {
      try {
        const response = await this.makeRequest(messages);
        return response;
      } catch (error) {
        lastError = error as Error;
        
        // Don't retry on auth errors
        if (error instanceof Error && error.message.includes('401')) {
          throw error;
        }

        // Wait before retry with exponential backoff
        if (attempt < this.options.maxRetries - 1) {
          const delay = this.options.retryDelay * Math.pow(2, attempt);
          await this.sleep(delay);
        }
      }
    }

    throw lastError || new Error('Failed to complete request after retries');
  }

  /**
   * Make the actual HTTP request
   */
  private async makeRequest(messages: ChatMessage[]): Promise<ChatCompletionResponse> {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), this.options.timeout);

    try {
      const response = await fetch(`${this.baseUrl}/chat/completions`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${this.config.apiKey}`,
        },
        body: JSON.stringify({
          model: this.config.model,
          messages,
          max_tokens: this.config.maxTokens,
        }),
        signal: controller.signal,
      });

      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(`API request failed: ${response.status} - ${errorText}`);
      }

      return await response.json() as ChatCompletionResponse;
    } finally {
      clearTimeout(timeoutId);
    }
  }

  /**
   * Simple prompt completion
   */
  async complete(prompt: string, systemPrompt?: string): Promise<string> {
    const messages: ChatMessage[] = [];
    
    if (systemPrompt) {
      messages.push({ role: 'system', content: systemPrompt });
    }
    
    messages.push({ role: 'user', content: prompt });

    const response = await this.chat(messages);
    return response.choices[0]?.message?.content || '';
  }

  /**
   * Parse JSON from LLM response
   */
  async completeJSON<T>(prompt: string, systemPrompt?: string): Promise<T> {
    const jsonSystemPrompt = (systemPrompt || '') + '\n\nRespond with valid JSON only. No markdown, no explanation.';
    const response = await this.complete(prompt, jsonSystemPrompt);
    
    // Try to extract JSON from response
    const jsonMatch = response.match(/\{[\s\S]*\}|\[[\s\S]*\]/);
    if (!jsonMatch) {
      throw new Error('No valid JSON found in response');
    }

    return JSON.parse(jsonMatch[0]) as T;
  }

  private sleep(ms: number): Promise<void> {
    return new Promise((resolve) => setTimeout(resolve, ms));
  }
}

/**
 * Create a Qwen client from config
 */
export function createLLMClient(config: LLMConfig, options?: LLMClientOptions): QwenClient {
  return new QwenClient(config, options);
}
