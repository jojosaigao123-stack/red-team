// Qwen Vision API client

import type { VisionConfig } from '../config/types.js';
import type { CaptchaResult, ImageAnalysis, ImageArea } from './types.js';

export interface VisionMessage {
  role: 'system' | 'user' | 'assistant';
  content: Array<{
    type: 'text' | 'image_url';
    text?: string;
    image_url?: { url: string };
  }>;
}

export interface VisionClientOptions {
  maxRetries?: number;
  retryDelay?: number;
  timeout?: number;
}

const DEFAULT_OPTIONS: Required<VisionClientOptions> = {
  maxRetries: 3,
  retryDelay: 1000,
  timeout: 120000, // Vision requests may take longer
};

/**
 * Qwen Vision API Client
 */
export class QwenVisionClient {
  private config: VisionConfig;
  private options: Required<VisionClientOptions>;
  private baseUrl: string;

  constructor(config: VisionConfig, options?: VisionClientOptions) {
    this.config = config;
    this.options = { ...DEFAULT_OPTIONS, ...options };
    this.baseUrl = 'https://dashscope.aliyuncs.com/compatible-mode/v1';
  }

  /**
   * Analyze an image with a text prompt
   */
  async analyzeImage(imageBuffer: Buffer, prompt: string): Promise<string> {
    const base64Image = imageBuffer.toString('base64');
    const dataUrl = `data:image/png;base64,${base64Image}`;

    const messages: VisionMessage[] = [
      {
        role: 'user',
        content: [
          { type: 'image_url', image_url: { url: dataUrl } },
          { type: 'text', text: prompt },
        ],
      },
    ];

    let lastError: Error | null = null;

    for (let attempt = 0; attempt < this.options.maxRetries; attempt++) {
      try {
        const response = await this.makeRequest(messages);
        return response;
      } catch (error) {
        lastError = error as Error;
        if (attempt < this.options.maxRetries - 1) {
          await this.sleep(this.options.retryDelay * Math.pow(2, attempt));
        }
      }
    }

    throw lastError || new Error('Vision request failed');
  }

  /**
   * Detect CAPTCHA in screenshot
   */
  async detectCaptcha(screenshot: Buffer): Promise<CaptchaResult> {
    const prompt = `Analyze this webpage screenshot for CAPTCHA elements.
If a CAPTCHA is present, identify:
1. The type (image, reCAPTCHA, hCaptcha, or other)
2. If it's a simple image CAPTCHA, try to read the text

Respond with JSON:
{
  "detected": true/false,
  "type": "image|recaptcha|hcaptcha|other",
  "solution": "text if readable",
  "error": "reason if cannot solve"
}`;

    try {
      const response = await this.analyzeImage(screenshot, prompt);
      const jsonMatch = response.match(/\{[\s\S]*\}/);
      if (jsonMatch) {
        const result = JSON.parse(jsonMatch[0]);
        return {
          detected: Boolean(result.detected),
          type: result.type,
          solved: Boolean(result.solution),
          solution: result.solution,
          error: result.error,
        };
      }
    } catch (error) {
      console.error('CAPTCHA detection failed:', error);
    }

    return {
      detected: false,
      solved: false,
    };
  }

  /**
   * Extract text from image
   */
  async extractText(image: Buffer): Promise<string[]> {
    const prompt = `Extract all visible text from this image.
Return a JSON array of text strings found:
["text1", "text2", ...]`;

    try {
      const response = await this.analyzeImage(image, prompt);
      const jsonMatch = response.match(/\[[\s\S]*\]/);
      if (jsonMatch) {
        return JSON.parse(jsonMatch[0]) as string[];
      }
    } catch (error) {
      console.error('Text extraction failed:', error);
    }

    return [];
  }

  /**
   * Analyze page screenshot for navigation elements
   */
  async analyzePageImage(screenshot: Buffer): Promise<ImageAnalysis> {
    const prompt = `Analyze this webpage screenshot.
Identify:
1. Text content visible in the image
2. Navigation elements (menus, buttons, links)
3. Important clickable areas

Respond with JSON:
{
  "textContent": ["text1", "text2"],
  "navigationElements": ["element1", "element2"],
  "importantAreas": [
    {"description": "string", "bounds": {"x": 0, "y": 0, "width": 100, "height": 50}, "isClickable": true}
  ]
}`;

    try {
      const response = await this.analyzeImage(screenshot, prompt);
      const jsonMatch = response.match(/\{[\s\S]*\}/);
      if (jsonMatch) {
        const result = JSON.parse(jsonMatch[0]);
        return {
          textContent: Array.isArray(result.textContent) ? result.textContent : [],
          navigationElements: Array.isArray(result.navigationElements) ? result.navigationElements : [],
          importantAreas: Array.isArray(result.importantAreas)
            ? result.importantAreas.map(this.validateImageArea)
            : [],
        };
      }
    } catch (error) {
      console.error('Page image analysis failed:', error);
    }

    return {
      textContent: [],
      navigationElements: [],
      importantAreas: [],
    };
  }

  private validateImageArea(area: ImageArea): ImageArea {
    return {
      description: String(area.description || ''),
      bounds: {
        x: Number(area.bounds?.x) || 0,
        y: Number(area.bounds?.y) || 0,
        width: Number(area.bounds?.width) || 0,
        height: Number(area.bounds?.height) || 0,
      },
      isClickable: Boolean(area.isClickable),
    };
  }

  private async makeRequest(messages: VisionMessage[]): Promise<string> {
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
        }),
        signal: controller.signal,
      });

      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(`Vision API request failed: ${response.status} - ${errorText}`);
      }

      const data = await response.json();
      return data.choices?.[0]?.message?.content || '';
    } finally {
      clearTimeout(timeoutId);
    }
  }

  private sleep(ms: number): Promise<void> {
    return new Promise((resolve) => setTimeout(resolve, ms));
  }
}

/**
 * Create a Vision client from config
 */
export function createVisionClient(config: VisionConfig, options?: VisionClientOptions): QwenVisionClient {
  return new QwenVisionClient(config, options);
}
