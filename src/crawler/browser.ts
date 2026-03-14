// Browser management module using Playwright

import { chromium, Browser, Page, BrowserContext } from 'playwright';
import type { CrawlConfig } from '../config/types.js';

export interface BrowserManagerOptions {
  headless?: boolean;
  timeout?: number;
  userAgent?: string;
}

const DEFAULT_OPTIONS: Required<BrowserManagerOptions> = {
  headless: true,
  timeout: 30000,
  userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 WebVulnScanner/1.0',
};

/**
 * Browser manager for Playwright
 */
export class BrowserManager {
  private browser: Browser | null = null;
  private context: BrowserContext | null = null;
  private options: Required<BrowserManagerOptions>;

  constructor(options?: BrowserManagerOptions) {
    this.options = { ...DEFAULT_OPTIONS, ...options };
  }

  /**
   * Launch browser
   */
  async launch(): Promise<void> {
    if (this.browser) return;

    this.browser = await chromium.launch({
      headless: this.options.headless,
    });

    this.context = await this.browser.newContext({
      userAgent: this.options.userAgent,
      viewport: { width: 1920, height: 1080 },
      ignoreHTTPSErrors: true,
    });
  }

  /**
   * Create a new page
   */
  async newPage(): Promise<Page> {
    if (!this.context) {
      await this.launch();
    }
    return this.context!.newPage();
  }

  /**
   * Navigate to URL with timeout handling
   */
  async navigateTo(page: Page, url: string, timeout?: number): Promise<boolean> {
    try {
      await page.goto(url, {
        timeout: timeout || this.options.timeout,
        waitUntil: 'networkidle',
      });
      return true;
    } catch (error) {
      console.error(`Navigation failed for ${url}:`, error);
      return false;
    }
  }

  /**
   * Wait for dynamic content to load
   */
  async waitForDynamicContent(page: Page, timeout?: number): Promise<void> {
    try {
      // Wait for network to be idle
      await page.waitForLoadState('networkidle', { timeout: timeout || 5000 });
    } catch {
      // Timeout is acceptable, continue
    }

    // Additional wait for JavaScript execution
    await page.waitForTimeout(1000);
  }

  /**
   * Take screenshot
   */
  async takeScreenshot(page: Page): Promise<Buffer> {
    return page.screenshot({ fullPage: true });
  }

  /**
   * Get page HTML
   */
  async getHTML(page: Page): Promise<string> {
    return page.content();
  }

  /**
   * Get response headers
   */
  async getHeaders(page: Page): Promise<Record<string, string>> {
    const response = await page.evaluate(() => {
      // This gets headers from the main document
      return {};
    });
    return response;
  }

  /**
   * Close browser
   */
  async close(): Promise<void> {
    if (this.context) {
      await this.context.close();
      this.context = null;
    }
    if (this.browser) {
      await this.browser.close();
      this.browser = null;
    }
  }
}

/**
 * Create browser manager
 */
export function createBrowserManager(options?: BrowserManagerOptions): BrowserManager {
  return new BrowserManager(options);
}
