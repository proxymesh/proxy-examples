#!/usr/bin/env node
/**
 * Crawlee HttpCrawler with proxy example.
 *
 * Configuration via environment variables:
 *     PROXY_URL       - Proxy URL (required), e.g., http://user:pass@proxy:8080
 *     TEST_URL        - URL to request (default: https://api.ipify.org?format=json)
 *
 * See: https://crawlee.dev/js/docs/guides/proxy-management
 */
import { Configuration, HttpCrawler, ProxyConfiguration } from 'crawlee';

const proxyUrl = process.env.PROXY_URL || process.env.HTTPS_PROXY;
if (!proxyUrl) {
    console.error('Error: Set PROXY_URL environment variable');
    process.exit(1);
}

const testUrl = process.env.TEST_URL || 'https://api.ipify.org?format=json';

const proxyConfiguration = new ProxyConfiguration({
    proxyUrls: [proxyUrl],
});

const config = new Configuration({ persistStorage: false });

const crawler = new HttpCrawler({
    proxyConfiguration,
    maxRequestsPerCrawl: 1,
    async requestHandler({ response, body }) {
        const text = typeof body === 'string' ? body : body.toString();
        console.log(`Status: ${response.statusCode}`);
        console.log(`Body: ${text}`);
    },
    failedRequestHandler({ request }, error) {
        console.error(`Error: ${error.message}`);
    },
}, config);

try {
    await crawler.run([testUrl]);

    if (crawler.stats.state.requestsFailed > 0) {
        process.exit(1);
    }
} catch (error) {
    console.error(`Error: ${error.message}`);
    process.exit(1);
}