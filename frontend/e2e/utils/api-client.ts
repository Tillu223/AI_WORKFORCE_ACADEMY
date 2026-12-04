import { Page, expect } from '@playwright/test';

export interface ApiCallMetrics {
  url: string;
  method: string;
  status: number;
  duration: number;
  timestamp: string;
}

export interface ApiResponse<T = any> {
  data: T;
  status: number;
  metrics: ApiCallMetrics;
}

export class ApiClient {
  private page: Page;
  private baseUrl: string;
  private metrics: ApiCallMetrics[] = [];

  constructor(page: Page, baseUrl: string = 'http://localhost:3000') {
    this.page = page;
    this.baseUrl = baseUrl;
    this.trackNetworkRequests();
  }

  private trackNetworkRequests() {
    this.page.on('response', (response) => {
      const request = response.request();
      if (request.url().includes('/api/')) {
        const metric: ApiCallMetrics = {
          url: request.url(),
          method: request.method(),
          status: response.status(),
          duration: 0,
          timestamp: new Date().toISOString(),
        };
        this.metrics.push(metric);
      }
    });
  }

  async get<T = any>(endpoint: string, options?: { headers?: Record<string, string> }): Promise<ApiResponse<T>> {
    const url = `${this.baseUrl}${endpoint}`;
    const startTime = Date.now();

    try {
      const response = await this.page.goto(url, { waitUntil: 'networkidle' });
      const duration = Date.now() - startTime;

      if (!response) {
        throw new Error(`Failed to fetch ${endpoint}`);
      }

      const status = response.status();
      const data = await response.json().catch(() => ({}));

      return {
        data,
        status,
        metrics: {
          url,
          method: 'GET',
          status,
          duration,
          timestamp: new Date().toISOString(),
        },
      };
    } catch (error) {
      throw new Error(`API GET ${endpoint} failed: ${String(error)}`);
    }
  }

  async post<T = any>(
    endpoint: string,
    payload?: Record<string, any>,
    options?: { headers?: Record<string, string> }
  ): Promise<ApiResponse<T>> {
    const url = `${this.baseUrl}${endpoint}`;
    const startTime = Date.now();

    try {
      const response = await this.page.evaluate(
        async ({ url, payload, headers }) => {
          const opts: RequestInit = {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
              ...headers,
            },
          };
          if (payload) {
            opts.body = JSON.stringify(payload);
          }
          const res = await fetch(url, opts);
          const data = await res.json().catch(() => ({}));
          return { data, status: res.status };
        },
        { url, payload, headers: options?.headers }
      );

      const duration = Date.now() - startTime;

      return {
        data: response.data,
        status: response.status,
        metrics: {
          url,
          method: 'POST',
          status: response.status,
          duration,
          timestamp: new Date().toISOString(),
        },
      };
    } catch (error) {
      throw new Error(`API POST ${endpoint} failed: ${String(error)}`);
    }
  }

  getMetrics(): ApiCallMetrics[] {
    return this.metrics;
  }

  clearMetrics(): void {
    this.metrics = [];
  }

  getMetricsByEndpoint(endpoint: string): ApiCallMetrics[] {
    return this.metrics.filter((m) => m.url.includes(endpoint));
  }

  getSlowestCall(minDuration = 200): ApiCallMetrics | undefined {
    return this.metrics
      .filter((m) => m.duration >= minDuration)
      .sort((a, b) => b.duration - a.duration)[0];
  }

  getFailedRequests(statusFrom = 400): ApiCallMetrics[] {
    return this.metrics.filter((m) => m.status >= statusFrom);
  }

  getAverageDuration(endpoint?: string): number {
    const calls = endpoint ? this.getMetricsByEndpoint(endpoint) : this.metrics;
    if (calls.length === 0) return 0;
    return Math.round(calls.reduce((sum, m) => sum + m.duration, 0) / calls.length);
  }

  getCallCount(endpoint?: string): number {
    return endpoint ? this.getMetricsByEndpoint(endpoint).length : this.metrics.length;
  }

  generateReport(): string {
    const lines = [
      'API Call Metrics Report',
      '='.repeat(50),
      `Total calls: ${this.metrics.length}`,
      `Average duration: ${this.getAverageDuration()}ms`,
      `Slowest call: ${this.getSlowestCall()?.duration || 0}ms`,
      `Failed requests: ${this.getFailedRequests().length}`,
      '',
      'Calls by endpoint:',
    ];

    const byEndpoint = new Map<string, { count: number; avgDuration: number }>();
    for (const metric of this.metrics) {
      const key = new URL(metric.url).pathname;
      if (!byEndpoint.has(key)) {
        byEndpoint.set(key, { count: 0, avgDuration: 0 });
      }
      const stats = byEndpoint.get(key)!;
      stats.count += 1;
      stats.avgDuration = (stats.avgDuration * (stats.count - 1) + metric.duration) / stats.count;
    }

    for (const [endpoint, stats] of byEndpoint) {
      lines.push(`  ${endpoint}: ${stats.count} calls, avg ${Math.round(stats.avgDuration)}ms`);
    }

    return lines.join('\n');
  }
}
