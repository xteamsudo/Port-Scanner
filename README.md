# Python Port Scanner

A small multithreaded TCP port scanner built with Python's `socket` module. I made it to understand how port scanning works under the hood instead of just running Nmap.

> **Use only on your own machine or on systems you have written permission to test.** Scanning other people's systems without permission can be illegal.

## Features

- Scan a single port, a list, or a range (`22`, `22,80,443`, `1-1000`)
- Multithreaded, so 10,000 ports on localhost take under a second
- Shows the service name for each open port
- Optional banner grabbing (`-b`)
- Save results to a text file (`-o`)
- Asks for confirmation before scanning a public IP

## Requirements

Python 3.8 or newer. No external libraries.

## Usage

```
python port_scanner.py <target> [options]
```

| Option | What it does | Default |
|---|---|---|
| `-p`, `--ports` | Ports to scan | `1-1024` |
| `-t`, `--threads` | Number of threads | `100` |
| `--timeout` | Seconds to wait per port | `0.5` |
| `-b`, `--banner` | Try to read the service banner | off |
| `-o`, `--output` | Save the result to a file | off |

Examples:

```
python port_scanner.py 127.0.0.1
python port_scanner.py 192.168.1.1 -p 1-65535 -t 200
python port_scanner.py localhost -p 22,80,443 -b -o result.txt
```

## Sample output

```
Scanning localhost (127.0.0.1) - 3 ports

PORT      SERVICE        BANNER
2222/tcp  unknown        SSH-2.0-OpenSSH_9.6 test
8000/tcp  unknown        

Done in 1.01 seconds
```

## How it works

1. The target is resolved to an IP address.
2. For each port, the script tries a full TCP connection with `connect_ex()`. A return value of `0` means the port is open.
3. A thread pool runs many of these checks at the same time.
4. For open ports, the service name comes from `socket.getservbyport()`. With `-b`, it also reads whatever the service sends first.

## Limitations

- TCP connect scan only. No SYN scan, no UDP, no IPv6.
- Banner grabbing only works for services that speak first (SSH, FTP, SMTP). Web servers stay quiet until you send a request.
- Firewalls that silently drop packets will make closed ports look filtered and slow the scan down.

## Ideas for later

- UDP scanning
- Basic OS guess from TTL
- Export results as JSON or CSV

## Disclaimer

This project is for learning and for testing systems you own. I am not responsible for misuse.
qqqqqqqqqqq
qqqq
