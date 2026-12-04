import { Page } from '@playwright/test';

export interface PerformanceMetric {
  route: string;
  metric: string;
  value: number;
  unit: string;
  timestamp: string;
  role?: string;
}

export interface PageLoadMetrics {
  route: string;
  domContentLoaded: number;
  loadComplete: number;
  firstPaint: number;
  firstContentfulPaint: number;
  largestContentfulPaint: number;
  cumulativeLayoutShift: number;
  apiCallCount: number;
  apiCallDuration: number;
  slowestApiCall: number;
  resourceCount: number;
  resourceSize: number;
}

export class PerformanceTracker {
  private page: Page;
  private metrics: PerformanceMetric[] = [];
  private pageMetrics: PageLoadMetrics[] = [];

  constructor(page: Page) {
    this.page = page;
  }

  async measurePageLoad(route: string, role?: string): Promise<PageLoadMetrics> {
    const startTime = Date.now();
    const navigationTiming = await this.page.evaluate(() => {
      const timing = performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming;
      return {
        domContentLoaded: timing.domContentLoadedEventEnd - timing.domContentLoadedEventStart,
        loadComplete: timing.loadEventEnd - timing.loadEventStart,
      };
    });

    const paintEntries = await this.page.evaluate(() => {
      const entries = performance.getEntriesByType('paint');
      const result: Record<string, number> = {};
      for (const entry of entries) {
        result[entry.name] = entry.startTime;
      }
      return result;
    });

    const cls = await this.page.evaluate(() => {
      const entries = performance.getEntriesByType('layout-shift') as PerformanceEntryList;
      let cls = 0;
      for (const entry of entries) {
        if (!(entry as any).hadRecentInput) {
          cls += (entry as any).value;
        }
      }
      return cls;
    });

    const resources = await this.page.evaluate(() => {
      const entries = performance.getEntriesByType('resource') as PerformanceResourceTiming[];
      return {
        count: entries.length,
        totalSize: entries.reduce((sum, e) => sum + (e.transferSize || 0), 0),
        slowest: Math.max(...entries.map((e) => e.duration), 0),
      };
    });

    const metrics: PageLoadMetrics = {
      route,
      domContentLoaded: navigationTiming.domContentLoaded,
      loadComplete: navigationTiming.loadComplete,
      firstPaint: paintEntries['first-paint'] || 0,
      firstContentfulPaint: paintEntries['first-contentful-paint'] || 0,
      largestContentfulPaint: await this.getLCP(),
      cumulativeLayoutShift: cls,
      apiCallCount: 0,
      apiCallDuration: 0,
      slowestApiCall: 0,
      resourceCount: resources.count,
      resourceSize: resources.totalSize,
    };

    this.pageMetrics.push(metrics);

    this.recordMetric(route, 'DOM Content Loaded', navigationTiming.domContentLoaded, 'ms', role);
    this.recordMetric(route, 'Load Complete', navigationTiming.loadComplete, 'ms', role);
    this.recordMetric(route, 'FCP', metrics.firstContentfulPaint, 'ms', role);
    this.recordMetric(route, 'LCP', metrics.largestContentfulPaint, 'ms', role);
    this.recordMetric(route, 'CLS', metrics.cumulativeLayoutShift, 'score', role);
    this.recordMetric(route, 'Resources', resources.count, 'count', role);
    this.recordMetric(route, 'Resource Size', resources.totalSize, 'bytes', role);

    return metrics;
  }

  private async getLCP(): Promise<number> {
    return this.page.evaluate(() => {
      const entries = performance.getEntriesByType('largest-contentful-paint') as PerformanceEntryList;
      if (entries.length > 0) {
        return entries[entries.length - 1].startTime;
      }
      return 0;
    });
  }

  async measureApiCall(endpoint: string, method: string = 'GET', duration: number): Promise<void> {
    this.recordMetric(endpoint, `${method} Duration`, duration, 'ms');
  }

  async trackNetworkActivity(route: string): Promise<{ calls: number; duration: number; slowest: number }> {
    const networkMetrics = await this.page.evaluate(() => {
      const entries = performance.getEntriesByType('resource') as PerformanceResourceTiming[];
      const apiEntries = entries.filter((e) => e.name.includes('/api/'));

      return {
        calls: apiEntries.length,
        duration: apiEntries.reduce((sum, e) => sum + e.duration, 0),
        slowest: Math.max(...apiEntries.map((e) => e.duration), 0),
      };
    });

    this.recordMetric(route, 'API Calls', networkMetrics.calls, 'count');
    this.recordMetric(route, 'API Duration', networkMetrics.duration, 'ms');
    this.recordMetric(route, 'Slowest API Call', networkMetrics.slowest, 'ms');

    return networkMetrics;
  }

  private recordMetric(route: string, metric: string, value: number, unit: string, role?: string): void {
    this.metrics.push({
      route,
      metric,
      value,
      unit,
      timestamp: new Date().toISOString(),
      role,
    });
  }

  getMetrics(): PerformanceMetric[] {
    return this.metrics;
  }

  getMetricsForRoute(route: string): PerformanceMetric[] {
    return this.metrics.filter((m) => m.route === route);
  }

  getMetricsForRole(role: string): PerformanceMetric[] {
    return this.metrics.filter((m) => m.role === role);
  }

  getMetricValue(route: string, metric: string): number | undefined {
    return this.metrics.find((m) => m.route === route && m.metric === metric)?.value;
  }

  getAverageMetric(metric: string): number {
    const values = this.metrics.filter((m) => m.metric === metric).map((m) => m.value);
    if (values.length === 0) return 0;
    return Math.round(values.reduce((a, b) => a + b, 0) / values.length);
  }

  checkThreshold(metric: string, threshold: number): { passed: boolean; actual: number; threshold: number } {
    const actual = this.getAverageMetric(metric);
    return {
      passed: actual <= threshold,
      actual: Math.round(actual),
      threshold,
    };
  }

  generateReport(): string {
    const lines = [
      'Performance Metrics Report',
      '='.repeat(50),
      `Total metrics collected: ${this.metrics.length}`,
      '',
      'By Route:',
    ];

    const byRoute = new Map<string, PerformanceMetric[]>();
    for (const metric of this.metrics) {
      if (!byRoute.has(metric.route)) {
        byRoute.set(metric.route, []);
      }
      byRoute.get(metric.route)!.push(metric);
    }

    for (const [route, metrics] of byRoute) {
      lines.push(`\n  ${route}:`);
      for (const metric of metrics) {
        lines.push(`    ${metric.metric}: ${metric.value.toFixed(2)} ${metric.unit}`);
      }
    }

    lines.push('', 'By Role:');
    const byRole = new Map<string | undefined, PerformanceMetric[]>();
    for (const metric of this.metrics) {
      const role = metric.role || 'unknown';
      if (!byRole.has(role)) {
        byRole.set(role, []);
      }
      byRole.get(role)!.push(metric);
    }

    for (const [role, metrics] of byRole) {
      lines.push(`\n  ${role}: ${metrics.length} metrics`);
    }

    return lines.join('\n');
  }

  exportMetrics(format: 'json' | 'csv' = 'json'): string {
    if (format === 'json') {
      return JSON.stringify(
        {
          metrics: this.metrics,
          pageMetrics: this.pageMetrics,
          generatedAt: new Date().toISOString(),
        },
        null,
        2
      );
    }

    const lines = ['route,metric,value,unit,role,timestamp'];
    for (const m of this.metrics) {
      lines.push(`"${m.route}","${m.metric}",${m.value},"${m.unit}","${m.role || ''}","${m.timestamp}"`);
    }
    return lines.join('\n');
  }
}
