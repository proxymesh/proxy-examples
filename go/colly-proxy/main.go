// Colly collector configured with an HTTP proxy.
//
// Configuration via environment variables:
//
//	PROXY_URL - Proxy URL (required; falls back to HTTPS_PROXY), e.g. http://user:pass@proxy.example.com:8080
//	TEST_URL  - URL to request (default: https://api.ipify.org?format=json)
//
// Documentation: https://pkg.go.dev/github.com/gocolly/colly/v2#Collector.SetProxy
package main

import (
	"fmt"
	"os"
	"time"

	"github.com/gocolly/colly/v2"
)

func main() {
	proxyURL := os.Getenv("PROXY_URL")
	if proxyURL == "" {
		proxyURL = os.Getenv("HTTPS_PROXY")
	}
	if proxyURL == "" {
		fmt.Fprintln(os.Stderr, "Error: Set PROXY_URL environment variable")
		os.Exit(1)
	}

	testURL := os.Getenv("TEST_URL")
	if testURL == "" {
		testURL = "https://api.ipify.org?format=json"
	}

	c := colly.NewCollector()
	c.SetRequestTimeout(30 * time.Second)
	if err := c.SetProxy(proxyURL); err != nil {
		fmt.Fprintf(os.Stderr, "Error: %v\n", err)
		os.Exit(1)
	}

	c.OnResponse(func(r *colly.Response) {
		fmt.Printf("Status: %d\n", r.StatusCode)
		fmt.Printf("Body: %s\n", r.Body)
	})

	c.OnError(func(_ *colly.Response, err error) {
		fmt.Fprintf(os.Stderr, "Error: %v\n", err)
		os.Exit(1)
	})

	if err := c.Visit(testURL); err != nil {
		fmt.Fprintf(os.Stderr, "Error: %v\n", err)
		os.Exit(1)
	}
}
