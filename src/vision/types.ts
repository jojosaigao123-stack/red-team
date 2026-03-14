// Vision model types for image analysis

export interface CaptchaResult {
  detected: boolean;
  type?: 'image' | 'recaptcha' | 'hcaptcha' | 'other';
  solved: boolean;
  solution?: string;
  error?: string;
}

export interface ImageAnalysis {
  textContent: string[];
  navigationElements: string[];
  importantAreas: ImageArea[];
}

export interface ImageArea {
  description: string;
  bounds: { x: number; y: number; width: number; height: number };
  isClickable: boolean;
}
