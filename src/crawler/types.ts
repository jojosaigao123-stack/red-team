// Crawler types for page crawling and element extraction

export interface CrawledPage {
  url: string;
  depth: number;
  html: string;
  screenshot?: Buffer;
  forms: FormElement[];
  links: string[];
  endpoints: Endpoint[];
  interactions: InteractiveElement[];
  headers: Record<string, string>;
  timestamp: Date;
}

export interface FormElement {
  action: string;
  method: string;
  inputs: InputField[];
  purpose?: string;
}

export interface InputField {
  name: string;
  type: string;
  id?: string;
  placeholder?: string;
  required: boolean;
}

export interface Endpoint {
  url: string;
  method: string;
  params: string[];
  source: 'link' | 'form' | 'ajax' | 'script';
}

export interface InteractiveElement {
  selector: string;
  type: 'button' | 'link' | 'dropdown' | 'tab' | 'modal';
  text?: string;
  action?: string;
}
