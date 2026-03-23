# DevOps Toolkit Guide

## Container Essentials

### Docker Quick Reference
```bash
# Build and run
docker build -t myapp .
docker run -d -p 8080:80 --name myapp myapp

# Debugging
docker logs -f myapp
docker exec -it myapp /bin/sh
docker inspect myapp

# Cleanup
docker system prune -a
docker volume prune

# Multi-stage build (Dockerfile)
# FROM node:18 AS build
# WORKDIR /app
# COPY . .
# RUN npm ci && npm run build
# FROM nginx:alpine
# COPY --from=build /app/dist /usr/share/nginx/html
```

### Kubernetes Essentials
```bash
# Cluster info
kubectl cluster-info
kubectl get nodes
kubectl top nodes

# Workloads
kubectl get pods -A
kubectl describe pod <pod>
kubectl logs -f <pod> -c <container>
kubectl exec -it <pod> -- /bin/sh

# Deployments
kubectl rollout status deployment/<name>
kubectl rollout undo deployment/<name>
kubectl scale deployment/<name> --replicas=3

# Debugging
kubectl get events --sort-by='.lastTimestamp'
kubectl port-forward svc/<name> 8080:80
```

## Infrastructure & Monitoring

### System Health Checks
| Command | Purpose |
|---------|---------|
| `htop` / `top` | CPU/memory usage |
| `iostat -x 1` | Disk I/O stats |
| `vmstat 1` | Virtual memory stats |
| `iftop` | Network bandwidth by connection |
| `dstat` | All-in-one resource stats |
| `ncdu /` | Disk usage analyzer |
| `lsof -i` | Open network connections |

### Log Analysis
```bash
# Tail multiple logs
tail -f /var/log/syslog /var/log/auth.log

# Find errors in last hour
journalctl --since "1 hour ago" -p err

# Apache/Nginx top IPs
awk '{print $1}' access.log | sort | uniq -c | sort -rn | head -20

# Count HTTP status codes
awk '{print $9}' access.log | sort | uniq -c | sort -rn
```

## Shell Productivity

### Essential CLI Tools
| Tool | Purpose | Install |
|------|---------|---------|
| fzf | Fuzzy finder | `brew install fzf` |
| ripgrep (rg) | Fast grep | `brew install ripgrep` |
| fd | Fast find | `brew install fd` |
| bat | Better cat | `brew install bat` |
| exa/eza | Better ls | `brew install eza` |
| tmux | Terminal multiplexer | `brew install tmux` |
| jq | JSON processor | `brew install jq` |
| httpie | Better curl | `brew install httpie` |

### Tmux Essentials
```
# Sessions
tmux new -s name     # New session
tmux ls              # List sessions
tmux a -t name       # Attach to session
Ctrl+b d             # Detach

# Windows
Ctrl+b c             # New window
Ctrl+b n/p           # Next/prev window
Ctrl+b ,             # Rename window

# Panes
Ctrl+b %             # Split vertical
Ctrl+b "             # Split horizontal
Ctrl+b arrow         # Navigate panes
```

## Git Workflow

```bash
# Pretty log
git log --oneline --graph --all --decorate

# Interactive staging
git add -p

# Stash with message
git stash push -m "work in progress"
git stash list
git stash pop

# Find which commit broke something
git bisect start
git bisect bad
git bisect good <commit>

# Clean merged branches
git branch --merged | grep -v main | xargs git branch -d
```

## Networking Troubleshooting

```bash
# DNS resolution
dig +trace domain.com
host -t ANY domain.com

# HTTP debugging
curl -vvv -o /dev/null https://domain.com
httpie GET https://domain.com

# Connection testing
mtr domain.com          # Traceroute + ping
nc -zv host 80          # Port check
ss -tlnp                # Listening ports
nmap -sV host           # Service detection

# Bandwidth testing
iperf3 -s               # Server
iperf3 -c server_ip     # Client
```

---
*From Secret Knowledge Tools - https://YOUR_DOMAIN.com*
*Based on The Book of Secret Knowledge (MIT License)*
