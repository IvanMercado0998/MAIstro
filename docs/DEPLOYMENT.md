# Deployment Guide

## 🚀 Production Deployment

### Docker Swarm (Simple)

```bash
# Initialize swarm
docker swarm init

# Deploy stack
docker stack deploy -c docker-compose.yml maistro

# Monitor
docker service ls
docker service logs maistro_backend

# Scale
docker service scale maistro_backend=3

# Remove
docker stack rm maistro
```

### Kubernetes (Advanced)

#### Prerequisites
```bash
# Install kubectl
# https://kubernetes.io/docs/tasks/tools/

# Configure cluster access
kubectl config use-context your-cluster

# Verify
kubectl cluster-info
```

#### Deploy
```bash
# Create namespace
kubectl create namespace maistro

# Create secrets (optional)
kubectl create secret generic maistro-env \
  --from-literal=ENVIRONMENT=production \
  -n maistro

# Deploy
kubectl apply -f k8s/ -n maistro

# Monitor
kubectl get pods -n maistro
kubectl logs -f -l app=backend -n maistro

# Port forward (for testing)
kubectl port-forward -n maistro svc/frontend 3000:80
kubectl port-forward -n maistro svc/backend 8000:8000
```

#### K8s Files

Create `k8s/backend-deployment.yaml`:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: backend
  template:
    metadata:
      labels:
        app: backend
    spec:
      containers:
      - name: backend
        image: maistro-backend:latest
        ports:
        - containerPort: 8000
        env:
        - name: PYTHONUNBUFFERED
          value: "1"
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "1Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 30
```

### Raspberry Pi (Edge)

#### 1. Flash OS
```bash
# Use Raspberry Pi Imager
# Download from https://www.raspberrypi.com/software/

# Or CLI:
xzcat raspios-bookworm-arm64-lite.img.xz | sudo dd of=/dev/sdX bs=4M status=progress
```

#### 2. Boot & Install Docker
```bash
ssh pi@raspberrypi.local
curl -sSL https://get.docker.com | sh
sudo usermod -aG docker pi
```

#### 3. Configure I²S Audio
```bash
# Edit /boot/config.txt
sudo nano /boot/config.txt

# Add:
dtoverlay=i2s-mic,bitclock=24,frameclock=48
dtoverlay=max98357a

# Reboot
sudo reboot
```

#### 4. Deploy MAIstro
```bash
git clone https://github.com/your-org/maistro.git
cd maistro
docker-compose up -d

# Verify
curl http://raspberrypi.local:8000/health
```

---

## 🔒 Production Configuration

### Environment Variables

Create `.env.prod`:
```bash
# Backend
PYTHONUNBUFFERED=1
ENVIRONMENT=production
LOG_LEVEL=INFO

# Audio
SAMPLE_RATE=48000
BUFFER_SIZE=512

# Database
DATABASE_URL=sqlite:////data/maistro.db

# Security (if adding auth)
SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24
```

### HTTPS/SSL

Using nginx with Let's Encrypt:

```bash
# Install Certbot
sudo apt install -y certbot python3-certbot-nginx

# Get certificate
sudo certbot certonly --standalone -d yourdomain.com

# Update nginx.conf
```

Update `frontend/nginx.conf`:
```nginx
server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    # ... rest of config
}

# Redirect HTTP → HTTPS
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}
```

### Database Backup

Automated backup script:

```bash
#!/bin/bash
# backup.sh

BACKUP_DIR=/backups/maistro
DB_PATH=/app/data/maistro.db
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# Local backup
sqlite3 $DB_PATH ".dump" > $BACKUP_DIR/maistro_$DATE.sql.gz

# Cloud backup (optional)
aws s3 cp $BACKUP_DIR/maistro_$DATE.sql.gz s3://your-bucket/backups/

# Keep only last 30 days
find $BACKUP_DIR -name "*.sql.gz" -mtime +30 -delete
```

Add to crontab:
```bash
crontab -e
# Add: 0 2 * * * /scripts/backup.sh
```

---

## 📊 Monitoring & Observability

### Health Checks

```bash
# Frontend health
curl http://localhost/

# Backend health
curl http://localhost:8000/health

# Database
sqlite3 data/maistro.db "SELECT COUNT(*) FROM sessions;"

# Services
docker-compose ps
docker service ls  # Swarm
kubectl get pods -n maistro  # K8s
```

### Logging

#### Docker
```bash
docker-compose logs --tail=100 backend
docker-compose logs -f --timestamps backend
```

#### Systemd
```bash
sudo journalctl -u maistro-backend -f --since "1 hour ago"
```

#### Application Logs
MAIstro logs to stdout:
```
[startup] MAIstro backend initialized
[session] Started session abc123
[audio] Stream started: 44100 Hz
[model] CREPE inference: 25 ms
```

### Prometheus Metrics (Optional)

Install Prometheus client:
```bash
pip install prometheus-client
```

Update `backend/main.py`:
```python
from prometheus_client import Counter, Histogram, start_http_server

# Metrics
pitch_estimations = Counter('maistro_pitch_estimations', 'Pitch estimations')
inference_latency = Histogram('maistro_inference_latency_ms', 'Inference time (ms)')

# Start metrics server
start_http_server(8001)

# Use in code
with inference_latency.time():
    freq, conf = ai_model.estimate_pitch(audio)
```

Scrape config:
```yaml
# prometheus.yml
scrape_configs:
  - job_name: maistro
    static_configs:
      - targets: ['localhost:8001']
```

---

## 🔄 Updates & Rollback

### Zero-Downtime Updates

```bash
# Build new image
docker-compose build --no-cache backend

# Update stack (Swarm)
docker stack deploy -c docker-compose.yml maistro

# K8s rolling update
kubectl set image deployment/backend backend=maistro-backend:v2 -n maistro

# Check rollout
kubectl rollout status deployment/backend -n maistro
```

### Rollback

```bash
# Swarm
docker service rollback maistro_backend

# K8s
kubectl rollout undo deployment/backend -n maistro

# Docker Compose (manual)
docker-compose down
git checkout previous-version
docker-compose up -d
```

---

## 🧪 Testing Deployment

### Load Testing

```bash
# Install Apache Bench
sudo apt install -y apache2-utils

# Test upload endpoint
ab -n 100 -c 10 http://localhost:8000/health

# Test WebSocket (using wscat)
npm install -g wscat
wscat -c ws://localhost:8000/ws/practice/test-session
```

### Stress Testing

```bash
# Using hey
go install github.com/rakyll/hey@latest
hey -n 10000 -c 100 http://localhost:8000/health
```

---

## 📋 Deployment Checklist

- [ ] Environment variables configured
- [ ] Database initialized and backed up
- [ ] SSL/HTTPS certificates installed
- [ ] Log rotation configured
- [ ] Health checks passing
- [ ] Monitoring/alerting set up
- [ ] Backup strategy in place
- [ ] Disaster recovery plan documented
- [ ] Load testing completed
- [ ] Team trained on deployment

---

## 🚨 Troubleshooting

### Services won't start
```bash
# Check logs
docker-compose logs backend

# Check resource constraints
docker stats

# Verify network
docker network ls
docker network inspect maistro_default
```

### High latency
```bash
# Check CPU usage
top -p $(pgrep -f uvicorn)

# Profile
python -m cProfile -s cumtime backend/main.py

# Check database
sqlite3 data/maistro.db "PRAGMA stats;"
```

### Out of disk space
```bash
# Cleanup old logs
find logs -name "*.log" -mtime +30 -delete

# Prune Docker
docker system prune -a

# Archive old sessions
sqlite3 data/maistro.db "DELETE FROM sessions WHERE ended_at < datetime('now', '-30 days');"
```

---

## 📚 References

- [Docker Docs](https://docs.docker.com/)
- [Kubernetes Docs](https://kubernetes.io/docs/)
- [Raspberry Pi Docs](https://www.raspberrypi.com/documentation/)
- [NGINX Docs](https://nginx.org/en/docs/)

---

For hardware setup, see [HARDWARE_GUIDE.md](./HARDWARE_GUIDE.md).
