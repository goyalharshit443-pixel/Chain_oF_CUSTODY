# Quick Start Guide

## 5-Minute Setup (Development)

### 1. Install Dependencies

```bash
python -m venv venv

# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Run Application

```bash
python app.py
```

Open: `http://localhost:5000`

**Default Login:**
- Username: `admin`
- Password: `admin123`

That's it! You're ready to go. ✅

---

## Production Setup (30 minutes)

### Step 1: Configure Environment

Copy and configure `.env`:

```bash
cp .env.example .env
nano .env
```

Essential configurations:

```bash
FLASK_ENV=production
SECRET_KEY=your-unique-secure-key-here
DATABASE_URL=postgresql://user:password@localhost/blockchain_db
STORAGE_TYPE=s3
AWS_S3_BUCKET=your-bucket
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret
```

### Step 2: Setup Database

**PostgreSQL (Recommended):**

```bash
# Install
sudo apt-get install postgresql postgresql-contrib

# Create database
psql -U postgres
CREATE DATABASE blockchain_db;
CREATE USER blockchain_admin WITH PASSWORD 'strong-password';
GRANT ALL PRIVILEGES ON DATABASE blockchain_db TO blockchain_admin;
\q
```

### Step 3: Configure Cloud Storage

**Option A: AWS S3**

```bash
# Create bucket
aws s3 mb s3://your-evidence-bucket --region us-east-1

# Create IAM user and get credentials
aws iam create-user --user-name blockchain-app
aws iam create-access-key --user-name blockchain-app

# Set in .env
STORAGE_TYPE=s3
AWS_S3_BUCKET=your-evidence-bucket
AWS_ACCESS_KEY_ID=AKIA...
AWS_SECRET_ACCESS_KEY=...
```

**Option B: Azure Blob**

```bash
# Create storage account
az storage account create \
  --name blockchainevidence \
  --resource-group mygroup \
  --location eastus

# Create container
az storage container create \
  --name evidence-files \
  --account-name blockchainevidence

# Set in .env
STORAGE_TYPE=azure
AZURE_STORAGE_CONNECTION_STRING=...
AZURE_CONTAINER_NAME=evidence-files
```

### Step 4: Run with Gunicorn

```bash
pip install gunicorn
gunicorn --workers 4 --bind 0.0.0.0:5000 app:app
```

Visit: `https://yourdomain.com` (configure NGINX/SSL)

---

## Feature Demonstrations

### Uploading Evidence

1. Login to dashboard
2. Click "Upload Evidence"
3. Select file (max 500MB)
4. Enter:
   - **Case ID**: CASE-2026-001-THEFT
   - **Officer**: Officer Jane Smith  
   - **Description**: Crime scene photo from building A
5. Click Upload
6. Evidence added to blockchain ✅

**Behind the scenes:**
- File hashed with SHA-256
- Stored in S3 / Local / Azure
- New block added to chain
- Activity logged

### Verifying Evidence Integrity

1. View Blockchain (`/chain`)
2. Click any evidence block
3. File downloaded and automatically verified
4. If tampered: **CRITICAL ERROR** shown
5. Activity logged

**How it works:**
- Download hash computed on-the-fly
- Compared to blockchain record
- Perfect match = Integrity verified ✅
- Mismatch = TAMPER ALERT 🚨

### Searching by Case

1. Dashboard → "View Cases"
2. Enter case ID: `CASE-2026-001-THEFT`
3. See all evidence for that case
4. View activity log for case
5. Download case report

### Admin Functions

1. Login as `admin` / `admin123`
2. Admin Panel shows:
   - Chain length and health
   - All evidence count
   - Recent activity
   - User list
   - Blockchain verification status

3. Verify Blockchain:
   - Button: "Verify Chain Integrity"
   - Shows: Valid ✅ or Issues 🚨

4. Run Simulation:
   - Generate 5 or 15 test evidence items
   - Useful for testing/demos

---

## Common Operations

### Upload Large File

```bash
# Max 500MB by default, change in config.py
# File extensions allowed: txt, pdf, doc, docx, jpg, png, gif, zip, log
```

### Check System Health

```bash
# Terminal
curl http://localhost:5000/health

# Response:
{
  "status": "healthy",
  "chain_length": 47,
  "timestamp": "2026-05-07T10:45:23.123456"
}
```

### View Logs

```bash
# Development logs (console)
tail -f logs/blockchain.log

# Production logs
sudo tail -f /opt/blockchain-evidence/logs/blockchain.log
```

### Add New User

Edit `data/users.json`:

```json
{
  "admin": {...},
  "newuser": {
    "password_hash": "<sha256_hash>",
    "role": "forensic_staff",
    "name": "Officer New User",
    "email": "newuser@forensics.local",
    "created_at": "2026-05-07T10:45:23"
  }
}
```

Generate hash:

```python
import hashlib
password = "user_password_123"
hash = hashlib.sha256(password.encode()).hexdigest()
print(hash)
```

### Export Blockchain

```python
import json
from blockchain import Blockchain

bc = Blockchain()
chain = bc.get_chain()

with open('blockchain_export.json', 'w') as f:
    json.dump(chain, f, indent=2)
```

### Verify Specific Block

```python
from blockchain import Blockchain, sha256_of_file

bc = Blockchain()
block = bc.get_block(5)  # Block index 5

print(f"Block {block['index']}")
print(f"Hash: {block['hash']}")
print(f"Evidence: {block['evidence_hash']}")
print(f"Case: {block['metadata']['case_id']}")
```

---

## Troubleshooting

### Port Already in Use

```bash
# Change port
python app.py --port 5001

# Or kill process using port 5000
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux
lsof -i :5000
kill -9 <PID>
```

### Database Connection Error

```bash
# Check environment variable
echo $DATABASE_URL

# Test PostgreSQL connection
psql -h localhost -U blockchain_admin -d blockchain_db

# For MySQL
mysql -h localhost -u blockchain_admin -p blockchain_db
```

### S3 Upload Fails

```bash
# Test AWS credentials
aws s3 ls

# Check IAM permissions
aws iam get-user-policy --user-name blockchain-app --policy-name S3Access

# Verify bucket exists
aws s3 ls s3://your-bucket
```

### File Not Downloading

Check logs:
```bash
tail -f logs/blockchain.log | grep DOWNLOAD
```

If "TAMPER_ALERT" appears:
- Evidence may be corrupted
- File hash doesn't match blockchain record
- Security incident logged

### Performance Issues

Optimize database:

```sql
-- PostgreSQL
CREATE INDEX idx_case_id ON blocks((metadata->>'case_id'));
ANALYZE;
```

Increase Gunicorn workers:

```bash
gunicorn --workers 8 app:app  # For 4-core CPU
```

---

## Testing Checklist

- [ ] Upload evidence file ✓
- [ ] View blockchain ✓
- [ ] Download evidence (verify integrity) ✓
- [ ] Search by case ID ✓
- [ ] View activity log ✓
- [ ] Verify blockchain integrity ✓
- [ ] Check health endpoint ✓
- [ ] View logs ✓
- [ ] Admin panel access ✓
- [ ] Run simulation ✓
- [ ] Test user login/logout ✓
- [ ] Different file types (jpg, pdf, txt, etc) ✓

---

## Environment Variables Reference

```bash
# Required
FLASK_ENV=production|development|testing
SECRET_KEY=your-secret-key

# Database (at least one)
DATABASE_URL=sqlite:///blockchain.db
# OR
DATABASE_URL=postgresql://user:pass@host/db
# OR
DATABASE_URL=mysql+pymysql://user:pass@host/db

# Storage (choose one)
STORAGE_TYPE=local|s3|azure

# For S3
AWS_S3_BUCKET=bucket-name
AWS_S3_REGION=us-east-1
AWS_ACCESS_KEY_ID=key
AWS_SECRET_ACCESS_KEY=secret

# For Azure
AZURE_STORAGE_CONNECTION_STRING=...
AZURE_CONTAINER_NAME=evidence-files

# For Local
LOCAL_STORAGE_PATH=data/evidence_files

# Security
SESSION_COOKIE_SECURE=True|False
LOG_LEVEL=DEBUG|INFO|WARNING|ERROR|CRITICAL
LOG_FILE=logs/blockchain.log
MAX_CONTENT_LENGTH=524288000  # 500MB
```

---

## Next Steps

1. ✅ **Complete** - Basic setup working
2. 📋 **Read** - [README.md](README.md) for full features
3. 🚀 **Deploy** - Follow [DEPLOYMENT.md](DEPLOYMENT.md)
4. 🔐 **Secure** - Change default passwords
5. 📊 **Monitor** - Set up logging and alerts
6. 🔄 **Backup** - Configure backup strategy

---

**Questions?** Check the logs: `logs/blockchain.log`

**Ready to deploy?** Follow: [DEPLOYMENT.md](DEPLOYMENT.md)
