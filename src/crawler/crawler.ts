// Main crawler implementation

import type { CrawlConfig } from '../config/types.js';
import type { CrawledPage, FormElement, Endpoint, InteractiveElement } from './types.js';
import { BrowserManager } from './browser.js';
import { extractForms, extractLinks, extractInteractiveElements, extractEndpoints } from './extractor.js';
import { parseRobotsTxt, isUrlAllowed, RobotsConfig } from './robots.js';
import { isSameOrigin, normalizeURL } from '../utils/url.js';

export interface CrawlerOptions {
  onPageCrawled?: (page: CrawledPage) => void;
  onPageDiscovered?: (url: string) => void;
  onError?: (error: Error, url: string) => void;
}

/**
 * Web crawler with depth and page limits
 */
export class Crawler {
  private config: CrawlConfig;
  private options: CrawlerOptions;
  private browserManager: BrowserManager;
  private visited: Set<string> = new Set();
  private queue: Array<{ url: string; depth: number }> = [];
  private robotsConfig: RobotsConfig | null = null;
  private baseOrigin: string = '';
  private stopped: boolean = false;

  constructor(config: CrawlConfig, options?: CrawlerOptions) {
    this.config = config;
    this.options = options || {};
    this.browserManager = new BrowserManager({
      timeout: config.timeout,
    });
  }

  /**
   * Start crawling from a URL
   */
  async *crawl(startUrl: string): AsyncGenerator<CrawledPage> {
    this.stopped = false;
    this.visited.clear();
    this.queue = [];

    const normalizedStart = normalizeURL(startUrl);
    this.baseOrigin = new URL(normalizedStart).origin;

    // Launch browser
    await this.browserManager.launch();

    try {
      // Fetch robots.txt if configured
      if (this.config.respectRobotsTxt) {
        await this.fetchRobotsTxt();
      }

      // Add start URL to queue
      this.queue.push({ url: normalizedStart, depth: 0 });
      this.options.onPageDiscovered?.(normalizedStart);

      // Process queue
      while (this.queue.length > 0 && !this.stopped) {
        // Check page limit
        if (this.visited.size >= this.config.maxPages) {
          break;
        }

        const item = this.queue.shift();
        if (!item) continue;

        const { url, depth } = item;

        // Skip if already visited
        if (this.visited.has(url)) continue;

        // Check depth limit
        if (depth > this.config.maxDepth) continue;

        // Check robots.txt
        if (this.robotsConfig && !isUrlAllowed(this.robotsConfig, new URL(url).pathname)) {
          continue;
        }

        // Crawl page
        const page = await this.crawlPage(url, depth);
        if (page) {
          this.visited.add(url);
          this.options.onPageCrawled?.(page);
          yield page;

          // Add discovered links to queue
          if (depth < this.config.maxDepth) {
            this.addLinksToQueue(page.links, depth + 1);
          }
        }
      }
    } finally {
      await this.browserManager.close();
    }
  }

  /**
   * Stop crawling
   */
  async stop(): Promise<void> {
    this.stopped = true;
    await this.browserManager.close();
  }

  /**
   * Crawl a single page
   */
  private async crawlPage(url: string, depth: number): Promise<CrawledPage | null> {
    const page = await this.browserManager.newPage();

    try {
      // Navigate to page
      const success = await this.browserManager.navigateTo(page, url, this.config.timeout);
      if (!success) {
        return null;
      }

      // Wait for dynamic content if configured
      if (this.config.waitForDynamic) {
        await this.browserManager.waitForDynamicContent(page);
      }

      // Get page content
      const html = await this.browserManager.getHTML(page);
      
      // Get response headers from page
      const headers: Record<string, string> = {};
      
      // Take screenshot
      let screenshot: Buffer | undefined;
      try {
        screenshot = await this.browserManager.takeScreenshot(page);
      } catch {
        // Screenshot failed, continue without it
      }

      // Extract elements
      const forms = extractForms(html, url);
      const links = extractLinks(html, url);
      const endpoints = extractEndpoints(html, url);
      const interactions = extractInteractiveElements(html);

      return {
        url,
        depth,
        html,
        screenshot,
        forms,
        links,
        endpoints,
        interactions,
        headers,
        timestamp: new Date(),
      };
    } catch (error) {
      this.options.onError?.(error as Error, url);
      return null;
    } finally {
      await page.close();
    }
  }

  /**
   * Fetch and parse robots.txt
   */
  private async fetchRobotsTxt(): Promise<void> {
    const robotsUrl = `${this.baseOrigin}/robots.txt`;
    const page = await this.browserManager.newPage();

    try {
      const success = await this.browserManager.navigateTo(page, robotsUrl, 10000);
      if (success) {
        const content = await page.evaluate(() => document.body.innerText);
        this.robotsConfig = parseRobotsTxt(content);
      }
    } catch {
      // robots.txt not available, allow all
      this.robotsConfig = null;
    } finally {
      await page.close();
    }
  }

  /**
   * Add links to crawl queue
   */
  private addLinksToQueue(links: string[], depth: number): void {
    for (const link of links) {
      // Only crawl same-origin links
      if (!isSameOrigin(link, this.baseOrigin)) continue;

      // Skip already visited or queued
      if (this.visited.has(link)) continue;
      if (this.queue.some((q) => q.url === link)) continue;

      this.queue.push({ url: link, depth });
      this.options.onPageDiscovered?.(link);
    }
  }

  /**
   * Get current progress
   */
  getProgress(): { visited: number; queued: number } {
    return {
      visited: this.visited.size,
      queued: this.queue.length,
    };
  }
}

/**
 * Create crawler instance
 */
export function createCrawler(config: CrawlConfig, options?: CrawlerOptions): Crawler {
  return new Crawler(config, options);
}
