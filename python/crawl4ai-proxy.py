#!/usr/bin/env python3
"""
Crawl4AI AsyncWebCrawler with an HTTP proxy.

Configuration via environment variables:
    PROXY_URL       - Proxy URL (required), e.g., http://user:pass@proxy:8080
    TEST_URL        - URL to request (default: https://api.ipify.org?format=json)

``BrowserConfig(proxy_config=...)`` with ``AsyncWebCrawler`` (credentials parsed from PROXY_URL).

Documentation: https://docs.crawl4ai.com/
"""
import asyncio
import os
import sys
from urllib.parse import unquote, urlsplit

from crawl4ai import AsyncWebCrawler
from crawl4ai.async_configs import BrowserConfig, CacheMode, CrawlerRunConfig, ProxyConfig

proxy_url = os.environ.get('PROXY_URL') or os.environ.get('HTTPS_PROXY')
if not proxy_url:
    print('Error: Set PROXY_URL environment variable', file=sys.stderr)
    sys.exit(1)

test_url = os.environ.get('TEST_URL', 'https://api.ipify.org?format=json')

parts = urlsplit(proxy_url)
server = f'{parts.scheme}://{parts.hostname}'
if parts.port is not None:
    server = f'{server}:{parts.port}'
proxy_username = unquote(parts.username) if parts.username else None
proxy_password = unquote(parts.password) if parts.password else None


async def main() -> None:
    browser_config = BrowserConfig(
        headless=True,
        proxy_config=ProxyConfig(
            server=server,
            username=proxy_username,
            password=proxy_password,
        ),
    )
    run_config = CrawlerRunConfig(cache_mode=CacheMode.BYPASS)

    async with AsyncWebCrawler(config=browser_config) as crawler:
        result = await crawler.arun(url=test_url, config=run_config)

    if not result.success:
        message = result.error_message or 'request failed'
        print(f'Error: {message}', file=sys.stderr)
        sys.exit(1)

    text = result.markdown if result.markdown is not None else (result.cleaned_html or '')
    print(f'Status: {result.status_code}')
    print(f'Body: {text}')


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as exc:
        print(f'Error: {exc}', file=sys.stderr)
        sys.exit(1)