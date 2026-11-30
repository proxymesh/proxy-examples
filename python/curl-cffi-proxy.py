#!/usr/bin/env python3
"""
curl_cffi with an HTTP proxy.

Configuration via environment variables:
    PROXY_URL       - Proxy URL (required), e.g., http://user:pass@proxy:8080
    TEST_URL        - URL to request (default: https://api.ipify.org?format=json)

Uses the requests-compatible API with ``proxies=``.

Documentation: https://curl-cffi.readthedocs.io/en/latest/advanced/proxies.html
"""
import os
import sys

from curl_cffi import requests

proxy_url = os.environ.get('PROXY_URL') or os.environ.get('HTTPS_PROXY')
if not proxy_url:
    print('Error: Set PROXY_URL environment variable', file=sys.stderr)
    sys.exit(1)

test_url = os.environ.get('TEST_URL', 'https://api.ipify.org?format=json')
proxies = {'http': proxy_url, 'https': proxy_url}

try:
    response = requests.get(test_url, proxies=proxies, timeout=30)
except requests.RequestsError as exc:
    print(f'Error: {exc}', file=sys.stderr)
    sys.exit(1)

print(f'Status: {response.status_code}')
print(f'Body: {response.text}')
