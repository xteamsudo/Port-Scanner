import argparse
import ipaddress
import socket
import sys
import time
from concurrent.futures import ThreadPoolExecutor


def parse_ports(text):
    ports = set()
    try:
        for part in text.split(","):
            if "-" in part:
                start, end = part.split("-")
                ports.update(range(int(start), int(end) + 1))
            else:
                ports.add(int(part))
    except ValueError:
        raise ValueError(f"'{text}' sahi format mein nahi hai (e.g. 1-1000 ya 22,80,443)")
    for p in ports:
        if p < 1 or p > 65535:
            raise ValueError(f"port {p} valid nahi hai (1-65535 hona chahiye)")
    return sorted(ports)


def get_service(port):
    try:
        return socket.getservbyport(port, "tcp")
    except OSError:
        return "unknown"


def grab_banner(sock):
    try:
        sock.settimeout(1)
        return sock.recv(100).decode(errors="ignore").strip()
    except OSError:
        return ""


def scan_port(ip, port, timeout, want_banner):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        if sock.connect_ex((ip, port)) == 0:
            banner = grab_banner(sock) if want_banner else ""
            return port, banner
    except OSError:
        pass
    finally:
        sock.close()
    return None


def is_local_target(ip):
    addr = ipaddress.ip_address(ip)
    return addr.is_private or addr.is_loopback


def main():
    parser = argparse.ArgumentParser(description="Simple TCP port scanner")
    parser.add_argument("target", help="IP address ya hostname")
    parser.add_argument("-p", "--ports", default="1-1024", help="e.g. 1-1000 ya 22,80,443")
    parser.add_argument("-t", "--threads", type=int, default=100)
    parser.add_argument("--timeout", type=float, default=0.5)
    parser.add_argument("-b", "--banner", action="store_true", help="service banner bhi nikalo")
    parser.add_argument("-o", "--output", help="result is file mein save karo")
    args = parser.parse_args()

    try:
        ip = socket.gethostbyname(args.target)
    except socket.gaierror:
        sys.exit(f"'{args.target}' resolve nahi hua")

    try:
        ports = parse_ports(args.ports)
    except ValueError as e:
        sys.exit(f"Ports galat hain: {e}")

    if not is_local_target(ip):
        answer = input(f"{ip} public IP hai. Kya tumhare paas isse scan karne ki permission hai? (y/n): ")
        if answer.strip().lower() != "y":
            sys.exit("Permission ke bina scan nahi hoga.")

    print(f"Scanning {args.target} ({ip}) - {len(ports)} ports\n")
    start = time.time()

    with ThreadPoolExecutor(max_workers=args.threads) as pool:
        results = pool.map(lambda p: scan_port(ip, p, args.timeout, args.banner), ports)
        open_ports = [r for r in results if r]

    lines = [f"{'PORT':<10}{'SERVICE':<15}BANNER"]
    for port, banner in open_ports:
        lines.append(f"{str(port) + '/tcp':<10}{get_service(port):<15}{banner}")

    if not open_ports:
        lines.append("Koi open port nahi mila")
    lines.append(f"\nDone in {time.time() - start:.2f} seconds")

    report = "\n".join(lines)
    print(report)

    if args.output:
        with open(args.output, "w") as f:
            f.write(f"Target: {args.target} ({ip})\n\n{report}\n")
        print(f"Result save hua: {args.output}")


if __name__ == "__main__":
    main()
