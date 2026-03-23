# Shell One-Liners Reference Card

## File Operations

```bash
# Find files modified in last 24h
find / -mtime -1 -type f 2>/dev/null

# Find large files (>100MB)
find / -size +100M -type f 2>/dev/null

# Find and delete empty directories
find . -type d -empty -delete

# Count files by extension
find . -type f | sed 's/.*\.//' | sort | uniq -c | sort -rn

# Recursive search and replace in files
grep -rl "old_string" . | xargs sed -i 's/old_string/new_string/g'

# Secure delete a file
shred -vfz -n 5 file.txt

# Compare two directories
diff <(ls dir1) <(ls dir2)
```

## Text Processing

```bash
# Print specific columns
awk '{print $1, $3}' file.txt

# Remove duplicate lines (preserving order)
awk '!seen[$0]++' file.txt

# Print lines between two patterns
sed -n '/START/,/END/p' file.txt

# Remove blank lines
grep -v '^$' file.txt

# Count occurrences of a word
grep -c "word" file.txt

# Extract emails from file
grep -oE '[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}' file.txt

# Extract URLs from file
grep -oE 'https?://[^ ]+' file.txt

# Sort by second column numerically
sort -t, -k2 -n file.csv

# Convert tabs to spaces
expand -t 4 file.txt > output.txt
```

## System Administration

```bash
# Top 10 processes by memory
ps aux --sort=-%mem | head -11

# Top 10 processes by CPU
ps aux --sort=-%cpu | head -11

# Kill all processes matching name
pkill -f "process_name"

# Watch disk space changes
watch -n 5 'df -h'

# Monitor file changes in real-time
inotifywait -m -r /path/to/watch

# Get system uptime and load
uptime

# List all cron jobs for all users
for user in $(cut -f1 -d: /etc/passwd); do crontab -u $user -l 2>/dev/null; done

# Disk usage by directory (sorted)
du -sh */ 2>/dev/null | sort -rh | head -20
```

## Networking

```bash
# Quick HTTP server
python3 -m http.server 8080

# Download file with resume
curl -C - -O https://example.com/file.zip

# Test TCP connection
echo >/dev/tcp/host/port && echo "open" || echo "closed"

# Get public IP
curl -s ifconfig.me

# DNS lookup all records
dig +short domain.com ANY

# Scan local network
nmap -sn 192.168.1.0/24

# Monitor network traffic by process
nethogs

# Capture HTTP requests
tcpdump -i any -A -s0 'port 80 or port 443'

# Simple TCP proxy with socat
socat TCP-LISTEN:8080,fork TCP:remote:80
```

## Data & Encoding

```bash
# Base64 encode/decode
echo "text" | base64
echo "dGV4dA==" | base64 -d

# URL encode
python3 -c "import urllib.parse; print(urllib.parse.quote('hello world'))"

# Generate random password
openssl rand -base64 32

# MD5/SHA256 checksum
md5sum file.txt
sha256sum file.txt

# JSON pretty print
cat file.json | python3 -m json.tool

# CSV to JSON
python3 -c "import csv,json,sys; print(json.dumps(list(csv.DictReader(open(sys.argv[1])))))" data.csv

# Hex dump
xxd file.bin | head
```

## Productivity

```bash
# Run command every N seconds
watch -n 2 'command'

# Time a command
time command

# Run command in background with nohup
nohup command &

# Parallel execution
cat urls.txt | xargs -P 10 -I {} curl -s {}

# Create timestamped backup
cp file.txt file.txt.$(date +%Y%m%d_%H%M%S).bak

# History search
history | grep "pattern"
# Or use Ctrl+R for reverse search

# Repeat last command with sudo
sudo !!
```

---
*From Secret Knowledge Tools - https://YOUR_DOMAIN.com*
*Based on The Book of Secret Knowledge (MIT License)*
