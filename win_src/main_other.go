//go:build !windows

// Test build: the same server without a window.
package main

import (
	"fmt"
	"net/http"
	"os"
)

func main() {
	if err := initServer(os.Args[1]); err != nil {
		panic(err)
	}
	platform.open = func(u string) { fmt.Println("OPEN", u) }
	platform.saved = func(f string) { fmt.Println("SAVED", f) }
	l, running := listen()
	if running {
		fmt.Println("already running")
		return
	}
	go updateUI()
	fmt.Println(addr)
	http.Serve(l, http.HandlerFunc(handler))
}
