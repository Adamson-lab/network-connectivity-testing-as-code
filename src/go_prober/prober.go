package main

import (
	"fmt"
	"net"
	"os"
	"strconv"
	"time"
)

type ProbeResult struct {
	Target    string
	Reachable bool
	ElapsedMs float64
	Detail    string
}

func checkTcpReachability(host string, port int, timeout time.Duration) ProbeResult {
	addr := net.JoinHostPort(host, strconv.Itoa(port))
	start := time.Now()
	conn, err := net.DialTimeout("tcp", addr, timeout)
	elapsedMs := float64(time.Since(start).Microseconds()) / 1000.0
	if err != nil {
		return ProbeResult{
			Target:    addr,
			Reachable: false,
			ElapsedMs: elapsedMs,
			Detail:    err.Error(),
		}
	}
	_ = conn.Close()
	return ProbeResult{
		Target:    addr,
		Reachable: true,
		ElapsedMs: elapsedMs,
		Detail:    "tcp_connect_ok",
	}
}

func main() {
	host := "127.0.0.1"
	port := 80
	if len(os.Args) > 1 {
		host = os.Args[1]
	}
	if len(os.Args) > 2 {
		if p, err := strconv.Atoi(os.Args[2]); err == nil {
			port = p
		}
	}
	res := checkTcpReachability(host, port, 150*time.Millisecond)
	fmt.Printf("go_prober target=%s reachable=%t elapsed_ms=%.3f detail=%q\n",
		res.Target, res.Reachable, res.ElapsedMs, res.Detail)
}
