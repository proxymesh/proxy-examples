// Run Go proxy examples.
// PROXY_URL is required (HTTPS_PROXY is the fallback).
// TEST_URL defaults to https://api.ipify.org?format=json.
package main

import (
	"context"
	"fmt"
	"net/url"
	"os"
	"os/exec"
	"strings"
	"time"
)

const exampleTimeout = 2 * time.Minute

var examples = []string{
	"colly-proxy",
}

func main() {
	list, help, filters := parseArgs(os.Args[1:])
	if help {
		fmt.Println(strings.TrimSpace(helpText))
		return
	}
	if list {
		fmt.Println("Available examples:")
		for _, name := range examples {
			fmt.Printf("  %s\n", name)
		}
		return
	}

	proxyURL := os.Getenv("PROXY_URL")
	if proxyURL == "" {
		proxyURL = os.Getenv("HTTPS_PROXY")
	}
	if proxyURL == "" {
		fmt.Fprintln(os.Stderr, "Error: Set PROXY_URL environment variable")
		fmt.Fprintln(os.Stderr)
		fmt.Fprintln(os.Stderr, "Example:")
		fmt.Fprintln(os.Stderr, "  export PROXY_URL='http://user:pass@proxy.example.com:8080'")
		os.Exit(1)
	}

	proxyParsed, _ := url.Parse(proxyURL)

	selected := selectExamples(filters)
	if len(selected) == 0 {
		fmt.Fprintln(os.Stderr, "No matching examples.")
		os.Exit(1)
	}

	testURL := os.Getenv("TEST_URL")
	if testURL == "" {
		testURL = "https://api.ipify.org?format=json"
	}

	proxyDisplay := proxyURL
	if proxyParsed != nil {
		proxyDisplay = proxyParsed.Redacted()
	}

	bar := strings.Repeat("=", 60)
	fmt.Println(bar)
	fmt.Println("Go Proxy Examples - Test Runner")
	fmt.Println(bar)
	fmt.Printf("Proxy URL:       %s\n", proxyDisplay)
	fmt.Printf("Test URL:        %s\n", testURL)
	fmt.Printf("Examples:        %d\n", len(selected))
	fmt.Println(bar)
	fmt.Println()

	passed, failed := 0, 0
	for _, name := range selected {
		fmt.Printf("[TEST] %s... ", name)
		ok, errMsg := runExample(name)
		if ok {
			fmt.Println("PASS")
			passed++
			continue
		}
		fmt.Println("FAIL")
		if errMsg != "" {
			fmt.Fprintf(os.Stderr, "  Error: %s\n", maskError(errMsg, proxyParsed))
		}
		failed++
	}

	fmt.Println()
	fmt.Println(bar)
	fmt.Printf("Results: %d passed, %d failed\n", passed, failed)
	fmt.Println(bar)
	if failed > 0 {
		os.Exit(1)
	}
}

const helpText = `
Run Go proxy examples.

Usage:
    go run run_tests.go [options] [example ...]

Options:
    -l, --list       List available examples
    -h, --help       Show this help message

Environment variables:
    PROXY_URL        Proxy URL (required; falls back to HTTPS_PROXY)
    TEST_URL         URL to request (default: https://api.ipify.org?format=json)

Example:
    export PROXY_URL='http://user:pass@proxy.example.com:8080'
    go run run_tests.go
`

func parseArgs(args []string) (list bool, help bool, filters []string) {
	for _, arg := range args {
		switch arg {
		case "-l", "--list":
			list = true
		case "-h", "--help":
			help = true
		default:
			if !strings.HasPrefix(arg, "-") {
				filters = append(filters, arg)
			}
		}
	}
	return list, help, filters
}

func selectExamples(filters []string) []string {
	if len(filters) == 0 {
		return examples
	}
	var selected []string
	for _, name := range examples {
		for _, filter := range filters {
			if strings.Contains(name, filter) {
				selected = append(selected, name)
				break
			}
		}
	}
	return selected
}

func runExample(name string) (bool, string) {
	ctx, cancel := context.WithTimeout(context.Background(), exampleTimeout)
	defer cancel()

	cmd := exec.CommandContext(ctx, "go", "run", "./"+name)
	out, err := cmd.CombinedOutput()
	if err == nil {
		return true, ""
	}
	if ctx.Err() == context.DeadlineExceeded {
		return false, "timeout after " + exampleTimeout.String()
	}
	msg := strings.TrimSpace(string(out))
	if msg == "" {
		return false, err.Error()
	}
	if i := strings.IndexByte(msg, '\n'); i >= 0 {
		msg = msg[:i]
	}
	return false, msg
}

func maskError(msg string, u *url.URL) string {
	if u == nil || u.User == nil {
		return msg
	}
	pass, ok := u.User.Password()
	if !ok || pass == "" {
		return msg
	}
	return strings.ReplaceAll(msg, pass, "****")
}
