# Deployment Guide

Complete guide to deploy the Personal AI Assistant to production.

## Deployment Options

- **Frontend**: Vercel, GitHub Pages, Netlify, AWS S3 + CloudFront
- **Backend**: Heroku, AWS EC2/Lambda, Google Cloud Run, Azure App Service, DigitalOcean
- **Database**: PostgreSQL on Managed Services
- **Caching**: Redis Cloud, ElastiCache

## Option 1: Deploy to Vercel + Heroku (Recommended for Beginners)

### Frontend Deployment (Vercel)

1. **Push to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git push origin main
   ```

2. **Deploy to Vercel**
   ```bash
   npm install -g vercel
   vercel login
   cd frontend
   vercel
   ```

3. **Configure Environment**
   - Set `API_BASE_URL` to your Heroku backend URL in vercel.json

### Backend Deployment (Heroku)

1. **Create Heroku Account**
   - Sign up at [heroku.com](https://www.heroku.com/)

2. **Install Heroku CLI**
   ```bash
   # macOS
   brew tap heroku/brew && brew install heroku
   
   # Windows
   Download from https://devcenter.heroku.com/articles/heroku-cli
   ```

3. **Create Heroku App**
   ```bash
   heroku login
   heroku create your-app-name
   ```

4. **Add Procfile**
   ```bash
   # Create Procfile in root directory
   echo "web: uvicorn server:app --host 0.0.0.0 --port $PORT" > Procfile
   ```

5. **Set Environment Variables**
   ```bash
   heroku config:set OPENAI_API_KEY=your-key
   heroku config:set ANTHROPIC_API_KEY=your-key
   # ... set all other keys
   ```

6. **Deploy**
   ```bash
   git push heroku main
   ```

7. **View Logs**
   ```bash
   heroku logs --tail
   ```

---

## Option 2: AWS Deployment

### Frontend (S3 + CloudFront)

1. **Create S3 Bucket**
   ```bash
   aws s3 mb s3://your-app-bucket
   ```

2. **Upload Files**
   ```bash
   aws s3 sync frontend/ s3://your-app-bucket/ --delete
   ```

3. **Enable Static Website Hosting**
   - AWS Console → S3 → Bucket Properties → Static website hosting
   - Index document: `index.html`
   - Error document: `index.html`

4. **Create CloudFront Distribution**
   - Origin: Your S3 bucket
   - Compress objects automatically
   - Enable HTTPS

### Backend (EC2)

1. **Launch EC2 Instance**
   ```bash
   # Ubuntu 22.04 LTS recommended
   # Instance type: t3.micro (free tier) or t3.small (production)
   ```

2. **Connect and Setup**
   ```bash
   # SSH into instance
   ssh -i your-key.pem ubuntu@your-instance-ip
   
   # Update system
   sudo apt update && sudo apt upgrade -y
   
   # Install Python
   sudo apt install python3 python3-pip python3-venv -y
   
   # Clone repo
   git clone your-repo
   cd your-repo
   ```

3. **Install Dependencies**
   ```bash
   cd backend
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

4. **Set Environment Variables**
   ```bash
   nano .env
   # Add all API keys
   ```

5. **Use Gunicorn**
   ```bash
   pip install gunicorn
   ```

6. **Create SystemD Service**
   ```bash
   sudo nano /etc/systemd/system/ai-assistant.service
   ```

   Add:
   ```ini
   [Unit]
   Description=AI Assistant API
   After=network.target

   [Service]
   User=ubuntu
   WorkingDirectory=/home/ubuntu/ai-assistant/backend
   Environment="PATH=/home/ubuntu/ai-assistant/backend/venv/bin"
   ExecStart=/home/ubuntu/ai-assistant/backend/venv/bin/gunicorn -w 4 -b 0.0.0.0:8000 server:app

   [Install]
   WantedBy=multi-user.target
   ```

7. **Start Service**
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl start ai-assistant
   sudo systemctl enable ai-assistant
   ```

8. **Setup Nginx Reverse Proxy**
   ```bash
   sudo apt install nginx -y
   sudo nano /etc/nginx/sites-available/default
   ```

   Add:
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;

       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

9. **Enable HTTPS with Let's Encrypt**
   ```bash
   sudo apt install certbot python3-certbot-nginx -y
   sudo certbot --nginx -d your-domain.com
   ```

---

## Option 3: Google Cloud Run (Serverless)

### Deploy Backend

1. **Create Project**
   ```bash
   gcloud projects create your-project-id
   gcloud config set project your-project-id
   ```

2. **Enable APIs**
   ```bash
   gcloud services enable run.googleapis.com
   gcloud services enable artifact-registry.googleapis.com
   ```

3. **Build and Deploy**
   ```bash
   gcloud run deploy ai-assistant \
     --source . \
     --platform managed \
     --region us-central1 \
     --port 8000 \
     --set-env-vars OPENAI_API_KEY=your-key
   ```

4. **Get URL**
   ```bash
   gcloud run services describe ai-assistant --region us-central1
   ```

---

## Option 4: Docker + DigitalOcean App Platform

1. **Build Docker Image**
   ```bash
   docker build -t ai-assistant:latest .
   ```

2. **Push to Docker Hub**
   ```bash
   docker login
   docker tag ai-assistant:latest your-username/ai-assistant:latest
   docker push your-username/ai-assistant:latest
   ```

3. **Deploy to DigitalOcean**
   - DigitalOcean App Platform → Create App
   - Select Docker Hub image
   - Configure environment variables
   - Deploy

---

## Database Setup (PostgreSQL)

### Local PostgreSQL

```bash
# Install
sudo apt install postgresql postgresql-contrib -y

# Create database
sudo -u postgres createdb ai_assistant
sudo -u postgres createuser ai_user
sudo -u postgres psql -c "ALTER USER ai_user WITH PASSWORD 'your-secure-password';"
```

### AWS RDS

```bash
# Create RDS Instance
aws rds create-db-instance \
  --db-instance-identifier ai-assistant-db \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --master-username admin \
  --master-user-password your-secure-password
```

### Update Backend

```python
# backend/server.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://ai_user:password@localhost/ai_assistant"
)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
```

---

## SSL/TLS Certificates

### Let's Encrypt (Free)

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot certonly --nginx -d your-domain.com
```

### AWS Certificate Manager

- AWS Console → Certificate Manager → Request certificate
- Validate domain ownership
- Use in CloudFront/ALB

---

## Monitoring & Logging

### Sentry (Error Tracking)

```bash
pip install sentry-sdk
```

```python
# backend/server.py
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn=os.getenv("SENTRY_DSN"),
    integrations=[FastApiIntegration()],
    traces_sample_rate=1.0
)
```

### CloudWatch (AWS)

```bash
pip install watchtower
```

### Loggly

```bash
pip install python-loggly
```

---

## Performance Optimization

### CDN for Frontend

```bash
# CloudFront invalidation
aws cloudfront create-invalidation \
  --distribution-id YOUR_DIST_ID \
  --paths "/*"
```

### Backend Caching

```bash
pip install redis
```

```python
# backend/integrations/cache.py
import redis
from functools import wraps
import pickle

redis_client = redis.Redis(host='localhost', port=6379)

def cache(expire_time=3600):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            cache_key = f"{func.__name__}:{args}:{kwargs}"
            
            # Check cache
            cached = redis_client.get(cache_key)
            if cached:
                return pickle.loads(cached)
            
            # Execute function
            result = await func(*args, **kwargs)
            
            # Store in cache
            redis_client.setex(cache_key, expire_time, pickle.dumps(result))
            return result
        return wrapper
    return decorator
```

---

## CI/CD Pipeline (GitHub Actions)

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Run Tests
      run: |
        pip install -r backend/requirements.txt
        pytest tests/
    
    - name: Deploy Backend
      run: |
        git push heroku main
      env:
        HEROKU_API_KEY: ${{ secrets.HEROKU_API_KEY }}
    
    - name: Deploy Frontend
      run: |
        npm install -g vercel
        vercel --prod
      env:
        VERCEL_TOKEN: ${{ secrets.VERCEL_TOKEN }}
```

---

## Security Checklist

- [ ] Enable HTTPS/SSL certificates
- [ ] Configure firewall rules
- [ ] Set up rate limiting
- [ ] Add API authentication (JWT tokens)
- [ ] Rotate API keys regularly
- [ ] Enable database encryption
- [ ] Set up audit logging
- [ ] Configure CORS properly
- [ ] Use environment variables for secrets
- [ ] Enable DDoS protection (CloudFlare, AWS Shield)
- [ ] Regular security audits
- [ ] Keep dependencies updated

---

## Domain Setup

### Point Domain to Deployment

**For Vercel Frontend:**
```
A Record: your-domain.com → Vercel IP
CNAME: www.your-domain.com → cname.vercel-dns.com
```

**For AWS CloudFront:**
```
A Record: your-domain.com → CloudFront distribution domain
```

**For Custom Backend:**
```
A Record: api.your-domain.com → Your server IP
```

---

## Maintenance

### Regular Updates

```bash
# Check for updates
pip list --outdated

# Update all packages
pip install --upgrade -r requirements.txt
```

### Backup Strategy

```bash
# Backup database
pg_dump ai_assistant > backup.sql

# Automate with cron
0 2 * * * pg_dump ai_assistant > /backups/db-$(date +\%Y\%m\%d).sql
```

### Scaling

- Start: Single server (EC2 t3.micro)
- Scale: Load balancer + multiple backends
- Advanced: Kubernetes with auto-scaling

---

## Cost Estimation

| Service | Free Tier | Estimated Monthly |
|---------|-----------|------------------|
| Vercel Frontend | ✓ | $0 |
| Heroku Backend | - | $7-50 |
| AWS RDS | ✓ (1 year) | $15-100 |
| Cloudflare DNS | ✓ | $0 |
| Total | - | $22-150 |

---

## Troubleshooting Deployment

### Issue: 502 Bad Gateway

**Solution:**
- Check backend logs: `heroku logs --tail`
- Ensure all environment variables are set
- Verify health endpoint: `/api/health`

### Issue: CORS Errors

**Solution:**
- Update `FRONTEND_URL` in backend config
- Check CORS middleware configuration
- Clear browser cache

### Issue: Slow Performance

**Solution:**
- Enable caching (Redis)
- Optimize database queries
- Use CDN for static files
- Implement lazy loading

---

## Support

- **Issues**: GitHub Issues
- **Docs**: Check `/docs` folder
- **Community**: Stack Overflow with `fastapi` tag

---

Deployment complete! Your AI Assistant is live! 🚀
