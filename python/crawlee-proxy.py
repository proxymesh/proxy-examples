#!/usr/bin/env python3
"""
Crawlee (Python) HttpCrawler with an HTTP proxy.

Configuration via environment variables:
    PROXY_URL       - Proxy URL (required), e.g., http://user:pass@proxy:8080
    TEST_URL        - URL to request (default: https://api.ipify.org?format=json)

Self-hosted ``ProxyConfiguration(proxy_urls=[...])`` with ``HttpCrawler`` (not Apify Proxy).

Documentation: https://crawlee.dev/python/docs/guides/proxy-management
"""
import asyncio
import os
import sys
import tempfile

os.environ.setdefault('CRAWLEE_LOG_LEVEL', 'ERROR')
os.environ.setdefault(
    'CRAWLEE_STORAGE_DIR',
    os.path.join(tempfile.gettempdir(), 'crawlee-proxy-example'),
)

from crawlee.crawlers import HttpCrawler, HttpCrawlingContext
from crawlee.proxy_configuration import ProxyConfiguration

proxy_url = os.environ.get('PROXY_URL') or os.environ.get('HTTPS_PROXY')
if not proxy_url:
    print('Error: Set PROXY_URL environment variable', file=sys.stderr)
    sys.exit(1)

test_url = os.environ.get('TEST_URL', 'https://api.ipify.org?format=json')


async def main() -> None:
    proxy_configuration = ProxyConfiguration(proxy_urls=[proxy_url])
    crawler = HttpCrawler(proxy_configuration=proxy_configuration, max_request_retries=0)
    captured: dict[str, object] = {}

    @crawler.router.default_handler
    async def handler(context: HttpCrawlingContext) -> None:
        body = (await context.http_response.read()).decode('utf-8', errors='replace')
        status = context.http_response.status_code
        captured['status'] = status
        captured['body'] = body
        print(f'Status: {status}')
        print(f'Body: {body}')

    await crawler.run([test_url])

    if 'status' not in captured:
        print('Error: request failed', file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as exc:
        print(f'Error: {exc}', file=sys.stderr)
        sys.exit(1)