# Cybersecurity Tools Cheatsheet

## Essential Security Scanning Tools

### Network Scanning
| Tool | Command | Purpose |
|------|---------|---------|
| nmap | `nmap -sV -sC -p- target` | Full port scan with service detection |
| masscan | `masscan -p1-65535 target --rate=1000` | Fast port scanner |
| RustScan | `rustscan -a target` | Fastest port scanner |
| zmap | `zmap -p 443 10.0.0.0/8` | Internet-wide scanner |

### DNS Reconnaissance
| Tool | Command | Purpose |
|------|---------|---------|
| subfinder | `subfinder -d domain.com` | Subdomain discovery |
| amass | `amass enum -d domain.com` | Advanced subdomain enum |
| fierce | `fierce --domain domain.com` | DNS recon |
| dig | `dig +short domain.com ANY` | DNS lookup |
| dnstwist | `dnstwist domain.com` | Phishing domain detection |

### SSL/TLS Testing
| Tool | Command | Purpose |
|------|---------|---------|
| testssl.sh | `testssl.sh domain.com` | TLS configuration testing |
| sslyze | `sslyze domain.com` | SSL scanner |
| openssl | `openssl s_client -connect host:443` | Manual SSL check |

### Web Application Security
| Tool | Command | Purpose |
|------|---------|---------|
| nikto | `nikto -h target` | Web vulnerability scanner |
| gobuster | `gobuster dir -u target -w wordlist` | Directory brute-force |
| sqlmap | `sqlmap -u "url?id=1"` | SQL injection testing |
| wfuzz | `wfuzz -c -w wordlist target/FUZZ` | Web fuzzer |

## Network Analysis

### Packet Capture
```bash
# Capture traffic on interface
tcpdump -i eth0 -w capture.pcap

# Filter specific host
tcpdump -i eth0 host 10.0.0.1

# Capture HTTP traffic
tcpdump -i eth0 port 80 -A

# Display ASCII text for grep
tcpdump -i eth0 -A -s0 port 80
```

### Network Monitoring
```bash
# Monitor connections in real-time
netstat -tlnp

# Graph connections by host
netstat -an | grep ESTABLISHED | awk '{print $5}' | cut -d: -f1 | sort | uniq -c | sort -rn

# Monitor bandwidth
iptraf-ng
vnstat -l
```

## OpenSSL Quick Reference

### Certificate Operations
```bash
# Generate RSA private key
openssl genrsa -out private.key 4096

# Generate CSR
openssl req -new -key private.key -out domain.csr

# Self-signed certificate
openssl req -newkey rsa:4096 -nodes -keyout domain.key -x509 -days 365 -out domain.crt

# View certificate details
openssl x509 -in cert.crt -text -noout

# Verify certificate chain
openssl verify -CAfile ca-bundle.crt domain.crt

# Check certificate expiry
openssl s_client -connect domain:443 2>/dev/null | openssl x509 -noout -dates
```

## SSH Essentials

```bash
# Generate ED25519 key (recommended)
ssh-keygen -t ed25519 -C "your_email"

# Local port forwarding
ssh -L 8080:remote:80 user@jumphost

# Remote port forwarding
ssh -R 8080:localhost:80 user@remote

# Dynamic SOCKS proxy
ssh -D 1080 user@remote

# Copy files securely
scp file.txt user@remote:/path/
rsync -avz -e ssh ./local/ user@remote:/path/
```

## Quick Security Checks

```bash
# Find SUID binaries
find / -perm -4000 -type f 2>/dev/null

# Check for world-writable files
find / -perm -o+w -type f 2>/dev/null

# List all listening services
ss -tlnp

# Check failed login attempts
grep "Failed password" /var/log/auth.log | tail -20

# View active connections
lsof -i -P -n | grep ESTABLISHED
```

---
*From Secret Knowledge Tools - https://YOUR_DOMAIN.com*
*Based on The Book of Secret Knowledge (MIT License)*
