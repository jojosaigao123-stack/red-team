// robots.txt parsing and URL checking module

export interface RobotsRule {
  userAgent: string;
  allow: string[];
  disallow: string[];
}

export interface RobotsConfig {
  rules: RobotsRule[];
  sitemaps: string[];
  crawlDelay?: number;
}

/**
 * Parse robots.txt content into structured rules
 */
export function parseRobotsTxt(content: string): RobotsConfig {
  const lines = content.split('\n').map((line) => line.trim());
  const rules: RobotsRule[] = [];
  const sitemaps: string[] = [];
  let crawlDelay: number | undefined;

  let currentRule: RobotsRule | null = null;

  for (const line of lines) {
    // Skip empty lines and comments
    if (!line || line.startsWith('#')) continue;

    const colonIndex = line.indexOf(':');
    if (colonIndex === -1) continue;

    const directive = line.substring(0, colonIndex).trim().toLowerCase();
    const value = line.substring(colonIndex + 1).trim();

    switch (directive) {
      case 'user-agent':
        // Start a new rule block
        if (currentRule) {
          rules.push(currentRule);
        }
        currentRule = {
          userAgent: value,
          allow: [],
          disallow: [],
        };
        break;

      case 'allow':
        if (currentRule && value) {
          currentRule.allow.push(value);
        }
        break;

      case 'disallow':
        if (currentRule && value) {
          currentRule.disallow.push(value);
        }
        break;

      case 'sitemap':
        if (value) {
          sitemaps.push(value);
        }
        break;

      case 'crawl-delay':
        const delay = parseInt(value, 10);
        if (!isNaN(delay) && delay > 0) {
          crawlDelay = delay;
        }
        break;
    }
  }

  // Don't forget the last rule
  if (currentRule) {
    rules.push(currentRule);
  }

  return { rules, sitemaps, crawlDelay };
}

/**
 * Check if a URL path is allowed by robots.txt rules
 */
export function isUrlAllowed(
  robotsConfig: RobotsConfig,
  urlPath: string,
  userAgent: string = '*'
): boolean {
  // Normalize the path
  const path = urlPath.startsWith('/') ? urlPath : `/${urlPath}`;

  // Find applicable rules (specific user-agent first, then wildcard)
  const applicableRules = robotsConfig.rules.filter(
    (rule) =>
      rule.userAgent === userAgent ||
      rule.userAgent === '*' ||
      rule.userAgent.toLowerCase() === userAgent.toLowerCase()
  );

  if (applicableRules.length === 0) {
    // No rules apply, allow by default
    return true;
  }

  // Sort rules: specific user-agent rules take precedence over wildcard
  const sortedRules = applicableRules.sort((a, b) => {
    if (a.userAgent === userAgent && b.userAgent !== userAgent) return -1;
    if (b.userAgent === userAgent && a.userAgent !== userAgent) return 1;
    if (a.userAgent === '*' && b.userAgent !== '*') return 1;
    if (b.userAgent === '*' && a.userAgent !== '*') return -1;
    return 0;
  });

  // Use the first (most specific) rule
  const rule = sortedRules[0];

  // Check disallow rules first
  for (const disallowPattern of rule.disallow) {
    if (matchesPattern(path, disallowPattern)) {
      // Check if there's a more specific allow rule
      for (const allowPattern of rule.allow) {
        if (matchesPattern(path, allowPattern) && allowPattern.length > disallowPattern.length) {
          return true;
        }
      }
      return false;
    }
  }

  // Check allow rules
  for (const allowPattern of rule.allow) {
    if (matchesPattern(path, allowPattern)) {
      return true;
    }
  }

  // Default: allow if no disallow matched
  return true;
}

/**
 * Check if a path matches a robots.txt pattern
 * Supports * wildcard and $ end anchor
 */
function matchesPattern(path: string, pattern: string): boolean {
  if (!pattern) return false;

  // Handle $ end anchor
  const hasEndAnchor = pattern.endsWith('$');
  const cleanPattern = hasEndAnchor ? pattern.slice(0, -1) : pattern;

  // Convert pattern to regex
  let regexPattern = cleanPattern
    .replace(/[.+?^{}()|[\]\\]/g, '\\$&') // Escape special regex chars except *
    .replace(/\*/g, '.*'); // Convert * to .*

  if (hasEndAnchor) {
    regexPattern += '$';
  }

  try {
    const regex = new RegExp(`^${regexPattern}`);
    return regex.test(path);
  } catch {
    // Invalid pattern, fall back to prefix matching
    return path.startsWith(cleanPattern);
  }
}

/**
 * Get crawl delay for a user agent
 */
export function getCrawlDelay(robotsConfig: RobotsConfig): number | undefined {
  return robotsConfig.crawlDelay;
}
