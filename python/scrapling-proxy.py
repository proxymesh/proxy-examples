#!/usr/bin/env python3
"""
Scrapling HTTP Fetcher with an HTTP proxy.

Configuration via environment variables:
    PROXY_URL       - Proxy URL (required), e.g., http://user:pass@proxy:8080
    TEST_URL        - URL to request (default: https://api.ipify.org?format=json)

Uses the static ``Fetcher`` (not browser fetchers) with ``proxy=``.

Documentation: https://scrapling.readthedocs.io/en/latest/fetching/static.html
"""
import os
import sys

from scrapling.fetchers import Fetcher

proxy_url = os.environ.get('PROXY_URL') or os.environ.get('HTTPS_PROXY')
if not proxy_url:
    print('Error: Set PROXY_URL environment variable', file=sys.stderr)
    sys.exit(1)

test_url = os.environ.get('TEST_URL', 'https://api.ipify.org?format=json')

try:
    page = Fetcher.get(test_url, proxy=proxy_url, timeout=30, retries=1)
except Exception as exc:
    print(f'Error: {exc}', file=sys.stderr)
    sys.exit(1)

body = page.body.decode('utf-8', errors='replace') if isinstance(page.body, bytes) else str(page.body)
print(f'Status: {page.status}')
print(f'Body: {body}')