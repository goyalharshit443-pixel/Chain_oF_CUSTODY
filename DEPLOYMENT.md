# Deployment Guide: Professional Evidence Blockchain System

## Overview

This guide covers deploying the Evidence Blockchain System to production with cloud storage and professional database backends.

## Pre-Deployment Checklist

- [ ] Generate strong `SECRET_KEY`
- [ ] Choose and provision database (PostgreSQL recommended)
- [ ] Choose and configure cloud storage (S3 or Azure)
- [ ] Obtain SSL/TLS certificates
- [ ] Configure SMTP for notifications (optional)
- [ ] Set up monitoring and logging
- [ ] Plan backup strategy
- [ ] Prepare user credentials

## Database Setup

### Option 1: PostgreSQL (Recommended)

**Install PostgreSQL:**

Windows:
```bash
choco install postgresql
```

Linux (Ubuntu/Debian):
```bash
sudo apt-get install postgresql postgresql-contrib
```

**Create Database:**

```bash
psql -U postgres
CREATE DATABASE blockchain_db;
CREATE USER blockchain_admin WITH PASSWORD 'strong-password-here';
ALTER ROLE blockchain_admin SET client_encoding TO 'utf8';
ALTER ROLE blockchain_admin SET default_transaction_isolation TO 'read committed';
ALTER ROLE blockchain_admin SET default_transaction_deferrable TO on;
ALTER ROLE blockchain_admin SET default_transaction_read_only TO off;
GRANT ALL PRIVILEGES ON DATABASE blockchain_db TO blockchain_admin;
\q
```

**Test Connection:**

```bash
psycopg2-binary should be installed (included in requirements.txt)
```

**Environment Setup:**

```bash
DATABASE_URL=postgresql://blockchain_admin:strong-password@localhost:5432/blockchain_db
```

### Option 2: MySQL

**Install MySQL:**

Windows:
```bash
choco install mysql
```

Linux (Ubuntu/Debian):
```bash
sudo apt-get install mysql-server
```

**Create Database:**

```bash
mysql -u root -p
CREATE DATABASE blockchain_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'blockchain_admin'@'localhost' IDENTIFIED BY 'strong-password-here';
GRANT ALL PRIVILEGES ON blockchain_db.* TO 'blockchain_admin'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

**Environment Setup:**

```bash
DATABASE_URL=mysql+pymysql://blockchain_admin:strong-password@localhost:3306/blockchain_db
```

## Cloud Storage Setup

### AWS S3 Setup

1. **Create S3 Bucket:**

```bash
aws s3 mb s3://your-org-evidence-blockchain --region us-east-1
```

2. **Enable Versioning (for data protection):**

```bash
aws s3api put-bucket-versioning \
  --bucket your-org-evidence-blockchain \
  --versioning-configuration Status=Enabled
```

3. **Enable Server-Side Encryption:**

```bash
aws s3api put-bucket-encryption \
  --bucket your-org-evidence-blockchain \
  --server-side-encryption-configuration '{
    "Rules": [{
      "ApplyServerSideEncryptionByDefault": {
        "SSEAlgorithm": "AES256"
      }
    }]
  }'
```

4. **Create IAM User:**

```bash
aws iam create-user --user-name blockchain-app
```

5. **Attach S3 Permissions:**

Create policy file `s3-policy.json`:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:PutObject",
        "s3:GetObject",
        "s3:DeleteObject",
        "s3:ListBucket",
        "s3:GetObjectVersion",
        "s3:GetBucketVersioning"
      ],
      "Resource": [
        "arn:aws:s3:::your-org-evidence-blockchain",
        "arn:aws:s3:::your-org-evidence-blockchain/*"
      ]
    }
  ]
}
```

Apply policy:

```bash
aws iam put-user-policy \
  --user-name blockchain-app \
  --policy-name S3Access \
  --policy-document file://s3-policy.json
```

6. **Generate Access Keys:**

```bash
aws iam create-access-key --user-name blockchain-app
```

7. **Environment Variables:**

```bash
STORAGE_TYPE=s3
AWS_S3_BUCKET=your-org-evidence-blockchain
AWS_S3_REGION=us-east-1
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
```

### Azure Blob Storage Setup

1. **Create Storage Account:**

```bash
az storage account create \
  --name blockchainevidence \
  --resource-group evidence-rg \
  --location eastus \
  --sku Standard_LRS
```

2. **Create Container:**

```bash
az storage container create \
  --name evidence-files \
  --account-name blockchainevidence
```

3. **Get Connection String:**

```bash
az storage account show-connection-string \
  --name blockchainevidence \
  --resource-group evidence-rg \
  --query connectionString -o tsv
```

4. **Environment Variables:**

```bash
STORAGE_TYPE=azure
AZURE_STORAGE_CONNECTION_STRING=DefaultEndpointsProtocol=https;AccountName=blockchainevidence;AccountKey=...
AZURE_CONTAINER_NAME=evidence-files
```

## Server Setup

### Linux Server (Ubuntu 20.04 LTS)

1. **Update System:**

```bash
sudo apt-get update && sudo apt-get upgrade -y
```

2. **Install Dependencies:**

```bash
sudo apt-get install -y \
  python3.11 \
  python3-pip \
  python3-venv \
  postgresql \
  nginx \
  git \
  curl \
  certbot \
  python3-certbot-nginx
```

3. **Clone Repository:**

```bash
cd /opt
sudo git clone https://github.com/yourorg/blockchain-evidence.git
cd blockchain-evidence
sudo chown -R www-data:www-data .
```

4. **Setup Python Environment:**

```bash
sudo python3 -m venv venv
sudo venv/bin/pip install -r requirements.txt
```

5. **Configure Environment:**

```bash
sudo cp .env.example .env
sudo nano .env  # Edit with production values
sudo chown www-data:www-data .env
sudo chmod 600 .env
```

6. **Create Systemd Service:**

Create `/etc/systemd/system/blockchain-evidence.service`:

```ini
[Unit]
Description=Evidence Blockchain System
After=network.target postgresql.service

[Service]
Type=notify
User=www-data
WorkingDirectory=/opt/blockchain-evidence
Environment="FLASK_ENV=production"
EnvironmentFile=/opt/blockchain-evidence/.env
ExecStart=/opt/blockchain-evidence/venv/bin/gunicorn \
  --workers 4 \
  --worker-class sync \
  --bind 127.0.0.1:5000 \
  --timeout 60 \
  app:app

Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable blockchain-evidence
sudo systemctl start blockchain-evidence
sudo systemctl status blockchain-evidence
```

7. **Configure NGINX:**

Create `/etc/nginx/sites-available/blockchain-evidence`:

```nginx
upstream blockchain_app {
    server 127.0.0.1:5000;
}

server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    # SSL Configuration
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # Security Headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "DENY" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;

    client_max_body_size 500M;

    location / {
        proxy_pass http://blockchain_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
    }

    location /static/ {
        alias /opt/blockchain-evidence/static/;
        expires 30d;
    }

    location /health {
        proxy_pass http://blockchain_app;
        access_log off;
    }
}
```

Enable site:

```bash
sudo ln -s /etc/nginx/sites-available/blockchain-evidence /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

8. **Setup SSL Certificates:**

```bash
sudo certbot --nginx -d yourdomain.com
```

9. **Setup Log Rotation:**

Create `/etc/logrotate.d/blockchain-evidence`:

```
/opt/blockchain-evidence/logs/*.log {
    daily
    rotate 30
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
    sharedscripts
    postrotate
        systemctl reload blockchain-evidence > /dev/null 2>&1 || true
    endscript
}
```

## Monitoring & Maintenance

### Health Checks

Monitor endpoint: `https://yourdomain.com/health`

```bash
# Check system status
curl -s https://yourdomain.com/health | jq .

# Setup monitoring (e.g., with cron)
*/5 * * * * curl -s https://yourdomain.com/health || \
  systemctl restart blockchain-evidence
```

### Backup Strategy

**Database Backup:**

```bash
# Daily PostgreSQL backup
0 2 * * * /opt/backup/backup-postgres.sh

# /opt/backup/backup-postgres.sh
#!/bin/bash
BACKUP_DIR="/opt/backups"
DATE=$(date +%Y%m%d_%H%M%S)
pg_dump -U blockchain_admin blockchain_db | \
  gzip > $BACKUP_DIR/blockchain_$DATE.sql.gz
# Upload to S3
aws s3 cp $BACKUP_DIR/blockchain_$DATE.sql.gz \
  s3://your-backups-bucket/blockchain/
```

**Evidence Files Backup:**

For S3: Enable versioning and cross-region replication

For Azure: Enable soft delete and backup policy

**Retention Policy:**

- Transaction logs: 90 days
- Full backups: 1 year
- Audit logs: 3 years

## Security Hardening

1. **Enable Firewall:**

```bash
sudo ufw enable
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
```

2. **Configure Fail2Ban:**

```bash
sudo apt-get install fail2ban
sudo systemctl enable fail2ban
```

3. **Regular Updates:**

```bash
sudo apt-get update && sudo apt-get upgrade -y
```

4. **Secret Management:**

Use AWS Secrets Manager or Azure Key Vault:

```bash
# AWS Secrets Manager
aws secretsmanager create-secret \
  --name blockchain/production \
  --secret-string file://secrets.json
```

## Testing Deployment

1. **Test Application:**

```bash
curl -X GET https://yourdomain.com/health
```

2. **Test Upload:**

- Login and upload test evidence file
- Verify file appears in database/cloud storage
- Download and verify SHA-256 hash

3. **Test Admin Functions:**

- Verify blockchain
- Check activity logs
- Run simulation

4. **Load Testing:**

```bash
ab -n 1000 -c 10 https://yourdomain.com/
```

## Troubleshooting Deployment

### Service Not Starting

```bash
sudo systemctl status blockchain-evidence
sudo journalctl -u blockchain-evidence -n 50
```

### Database Connection Issues

```bash
# Test PostgreSQL connection
psql -h localhost -U blockchain_admin -d blockchain_db -c "SELECT 1;"
```

### S3 Upload Failures

```bash
# Test AWS credentials
aws s3 ls s3://your-org-evidence-blockchain
```

### NGINX Issues

```bash
sudo nginx -t
sudo systemctl restart nginx
sudo tail -f /var/log/nginx/error.log
```

## Performance Optimization

### Database Tuning

```sql
-- PostgreSQL performance tuning
ALTER SYSTEM SET max_connections = 200;
ALTER SYSTEM SET shared_buffers = '256MB';
ALTER SYSTEM SET effective_cache_size = '1GB';
SELECT pg_reload_conf();
```

### Gunicorn Workers

```bash
# Optimal: 2 * CPU_cores + 1
# For 4-core server: 9 workers
gunicorn --workers 9 app:app
```

### Caching

Use Redis for session caching (optional):

```python
# In app.py
from flask_caching import Cache
cache = Cache(app, config={'CACHE_TYPE': 'redis'})
```

## Support & Contact

For production issues:
1. Check `/var/log/blockchain-evidence/` logs
2. Monitor at `/health` endpoint
3. Review PostgreSQL logs: `/var/log/postgresql/`

---

**Last Updated:** May 7, 2026
