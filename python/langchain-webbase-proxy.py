#!/usr/bin/env python3
"""
langchain-community WebBaseLoader with an HTTP proxy.

Configuration via environment variables:
    PROXY_URL       - Proxy URL (required), e.g., http://user:pass@proxy:8080
    TEST_URL        - URL to request (default: https://api.ipify.org?format=json)

Documentation: https://python.langchain.com/api_reference/community/document_loaders/langchain_community.document_loaders.web_base.WebBaseLoader.html
"""
import os
import sys

from langchain_community.document_loaders import WebBaseLoader

proxy_url = os.environ.get('PROXY_URL') or os.environ.get('HTTPS_PROXY')
if not proxy_url:
    print('Error: Set PROXY_URL environment variable', file=sys.stderr)
    sys.exit(1)

test_url = os.environ.get('TEST_URL', 'https://api.ipify.org?format=json')
proxies = {'http': proxy_url, 'https': proxy_url}

try:
    documents = WebBaseLoader(test_url, proxies=proxies).load()
except Exception as exc:
    print(f'Error: {exc}', file=sys.stderr)
    sys.exit(1)

if not documents:
    print('Error: no documents loaded', file=sys.stderr)
    sys.exit(1)

print(documents[0].page_content)
