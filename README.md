# Professional Evidence Blockchain System

A secure, enterprise-grade blockchain-based evidence management system designed for law enforcement and forensic investigations. This system ensures evidence integrity through cryptographic hashing and maintains immutable audit trails.

## 🎯 Key Features

### Professional Infrastructure
- **Multi-Backend Storage**: Local filesystem, AWS S3, or Azure Blob Storage
- **Pluggable Database**: JSON (dev), SQLite (default), PostgreSQL/MySQL (production)
- **Enterprise Security**: HTTPS-only, secure sessions, CSRF protection, role-based access control
- **Comprehensive Logging**: Structured logging with audit trails and tamper alerts
- **Production Ready**: Gunicorn WSGI server configuration, health checks, error handling

### Blockchain Features
- **Cryptographic Integrity**: SHA-256 hashing of all evidence files
- **Immutable Chain**: Linked blocks with previous hash verification
- **Real-time Tamper Detection**: Automatic detection of file modifications
- **Audit Trail**: Complete activity log with user, timestamp, and action tracking
- **Case Management**: Organize evidence by case ID with full activity history

### Security & Compliance
- **Role-Based Access Control**: Admin, Forensic Staff, Lawyer, Viewer roles
- **Secure Authentication**: Password hashing with SHA-256
- **Evidence Validation**: File extension whitelisting, size limits
- **Security Headers**: Talisman integration for defense against common attacks
- **Tamper Alerts**: Immediate logging of integrity violations

## 📋 System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Web Application Layer                   │
│  (Flask + Talisman + Role-Based Access Control)             │
└─────────────────────────────────────────────────────────────┘
                              ↓
         ┌────────────────────────────────────────┐
         │      Blockchain Logic                   │
         │  (Immutable Block Chain + Verification)│
         └────────────────────────────────────────┘
          ↙                                      ↖
┌──────────────────┐              ┌──────────────────┐
│ Storage Backend  │              │ Database Backend │
│ - Local FS       │              │ - JSON (Dev)     │
│ - AWS S3         │              │ - PostgreSQL     │
│ - Azure Blob     │              │ - MySQL          │
└──────────────────┘              └──────────────────┘
```

## 🚀 Quick Start

### Development Setup

1. **Clone and setup virtual environment:**
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Run development server:**
```bash
python app.py
```

Access at `http://localhost:5000`

**Default Test Credentials:**
- Admin: `admin` / `admin123`
- Forensic: `forensic1` / `forensic123`
- Lawyer: `lawyer1` / `lawyer123`

## 📦 Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```bash
# Flask
FLASK_ENV=production
SECRET_KEY=your-super-secure-key-change-this

# Storage
STORAGE_TYPE=local  # or 's3' or 'azure'

# Database
DATABASE_URL=sqlite:///blockchain.db
# DATABASE_URL=postgresql://user:pass@localhost/blockchain
```

### Storage Configuration

#### Local Storage (Development)
```bash
STORAGE_TYPE=local
LOCAL_STORAGE_PATH=data/evidence_files
```

#### AWS S3 (Production)
```bash
STORAGE_TYPE=s3
AWS_S3_BUCKET=your-bucket-name
AWS_S3_REGION=us-east-1
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret
```

#### Azure Blob Storage (Production)
```bash
STORAGE_TYPE=azure
AZURE_STORAGE_CONNECTION_STRING=...
AZURE_CONTAINER_NAME=evidence-files
```

### Database Configuration

#### SQLite (Default - Development)
```bash
DATABASE_URL=sqlite:///blockchain.db
```

#### PostgreSQL (Production)
```bash
DATABASE_URL=postgresql://user:password@localhost:5432/blockchain_db
pip install psycopg2-binary
```

#### MySQL (Production)
```bash
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/blockchain
pip install PyMySQL
```

## 🔐 Security Features

### Authentication
- SHA-256 password hashing
- Secure session management with HTTPOnly cookies
- Automatic logout after 8 hours
- Login attempt logging

### Authorization
- Role-based access control
- Permission-based decorators
- Unauthorized access alerts

### Data Protection
- File integrity verification (SHA-256)
- Tamper detection on download
- Immutable blockchain records
- Encrypted storage in cloud backends

### Audit Trail
- Every action logged with timestamp, user, role
- Case-based activity tracking
- Tamper alerts logged immediately
- User activity history

## 📊 Deployment

### Docker Deployment

Create `Dockerfile`:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
ENV FLASK_ENV=production
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
```

Build and run:
```bash
docker build -t blockchain-evidence .
docker run -p 5000:5000 -e FLASK_ENV=production blockchain-evidence
```

### Production Server

Install Gunicorn:
```bash
pip install gunicorn
```

Run with Gunicorn:
```bash
gunicorn --workers 4 --bind 0.0.0.0:5000 app:app
```

### NGINX Reverse Proxy

```nginx
server {
    listen 443 ssl http2;
    server_name yourdomain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

## 🔍 Key Improvements Over Original

| Aspect | Original | Professional |
|--------|----------|--------------|
| **Storage** | Localhost only | Cloud + Local support |
| **Database** | Hardcoded JSON | Pluggable DB backends |
| **Credentials** | Hardcoded in code | Environment variables |
| **Security** | Basic | Enterprise-grade (Talisman, HTTPS, RBAC) |
| **Logging** | None | Comprehensive audit trail |
| **Config** | Scattered | Centralized config.py |
| **Error Handling** | Basic | Comprehensive with logging |
| **Input Validation** | Minimal | Strict validation |
| **Production Ready** | No | Yes (Gunicorn, health checks) |
| **Scalability** | Not designed | Multi-instance ready |
| **Monitoring** | None | Health check endpoint |

## 📖 API Endpoints

### Public
- `GET /health` - Health check (JSON)

### Authentication
- `GET /login` - Login page
- `POST /login` - Authenticate
- `GET /logout` - Logout

### Main Features
- `GET /` - Upload evidence
- `GET /chain` - View blockchain
- `GET /case/<case_id>` - View case evidence
- `GET /activity` - View audit trail
- `GET /evidence/<index>` - Download evidence (with verification)

### Admin
- `GET /admin` - Admin panel
- `POST /admin/verify` - Verify blockchain integrity (JSON)
- `GET /simulation` - Simulation interface
- `POST /simulation/run` - Run simulation

## 🧪 Testing

Run tests:
```bash
pytest
pytest --cov=.
```

## 📝 Logging

Logs are stored in `logs/blockchain.log` with rotation (10MB max, 10 backups).

Log levels:
- `DEBUG` - Detailed information
- `INFO` - General information
- `WARNING` - Warning messages
- `ERROR` - Error messages
- `CRITICAL` - Critical errors

## 🛠️ Troubleshooting

### Database Connection Error
- Check `DATABASE_URL` environment variable
- Verify database server is running
- For PostgreSQL: `psycopg2-binary` must be installed

### S3 Upload Error
- Verify AWS credentials
- Check bucket permissions
- Confirm bucket region

### Session Timeout
- Session expires after 8 hours of inactivity
- Increase via `PERMANENT_SESSION_LIFETIME` in config.py

## 📞 Support

For issues or questions, check:
1. `logs/blockchain.log` for error details
2. `.env.example` for configuration reference
3. Built-in `/health` endpoint for system status

## 📄 License

This system is designed for law enforcement and forensic investigations. All usage must comply with local laws and regulations.

## 🔄 Version History

**v2.0.0** (Current)
- Cloud storage support (S3, Azure)
- Pluggable database backends
- Enterprise security features
- Comprehensive logging and monitoring
- Production-ready deployment

**v1.0.0** (Original)
- Basic blockchain implementation
- Local filesystem storage
- Simple authentication

---

**Last Updated:** May 7, 2026
**Maintainers:** Evidence Blockchain Team
