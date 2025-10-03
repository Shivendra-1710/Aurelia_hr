# 🔧 AureliaHR Backend Configuration Guide

## 📋 Complete Step-by-Step Setup Guide

This guide will help you configure all environment variables and set up the AureliaHR backend with **100% open-source components**.

## 🚀 Quick Start (Automated Setup)

**Run the automated setup script:**
```bash
chmod +x setup.sh
./setup.sh
```

This script will automatically:
- Install all dependencies
- Set up PostgreSQL and Redis
- Configure environment variables
- Install and configure Ollama (open-source AI)
- Initialize the database
- Test all connections

## 📝 Manual Configuration Guide

### **1. Database Configuration (PostgreSQL)**

#### **Installation:**
```bash
# macOS
brew install postgresql
brew services start postgresql

# Linux (Ubuntu/Debian)
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib
sudo systemctl start postgresql
```

#### **Database Setup:**
```bash
# Connect to PostgreSQL
sudo -u postgres psql

# Create databases and user
CREATE DATABASE aureliahr_db;
CREATE DATABASE aureliahr_test_db;
CREATE USER aureliahr_user WITH PASSWORD 'aureliahr_password';
GRANT ALL PRIVILEGES ON DATABASE aureliahr_db TO aureliahr_user;
GRANT ALL PRIVILEGES ON DATABASE aureliahr_test_db TO aureliahr_user;
\q
```

#### **Environment Variables:**
```env
DATABASE_URL=postgresql://aureliahr_user:aureliahr_password@localhost:5432/aureliahr_db
DATABASE_URL_TEST=postgresql://aureliahr_user:aureliahr_password@localhost:5432/aureliahr_test_db
```

### **2. Redis Configuration**

#### **Installation:**
```bash
# macOS
brew install redis
brew services start redis

# Linux
sudo apt-get install redis-server
sudo systemctl start redis-server
```

#### **Test Connection:**
```bash
redis-cli ping
# Should return: PONG
```

#### **Environment Variables:**
```env
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

### **3. JWT Security Configuration**

#### **Generate Secure Keys:**
```bash
# Generate secret key (32+ characters)
python3 -c "import secrets; print(secrets.token_urlsafe(32))"

# Generate encryption key (32 characters)
python3 -c "import secrets; print(secrets.token_urlsafe(32)[:32])"
```

#### **Environment Variables:**
```env
SECRET_KEY=your-generated-secret-key-here-make-it-32-plus-characters
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
ENCRYPTION_KEY=your-32-character-encryption-key
BCRYPT_ROUNDS=12
```

### **4. AI/LLM Configuration (Open Source)**

#### **Option A: Ollama (Recommended - Local LLM)**

**Installation:**
```bash
# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Start Ollama service
ollama serve

# Download models (in another terminal)
ollama pull llama2
ollama pull codellama
ollama pull mistral
```

**Environment Variables:**
```env
OLLAMA_BASE_URL=http://localhost:11434
AI_MODEL=llama2
AI_MAX_TOKENS=1000
AI_TEMPERATURE=0.7
```

#### **Option B: Hugging Face Transformers**

**Setup:**
1. Create account at [Hugging Face](https://huggingface.co/)
2. Generate API token from [Settings > Access Tokens](https://huggingface.co/settings/tokens)
3. Install dependencies: `pip install transformers torch`

**Environment Variables:**
```env
HUGGINGFACE_API_KEY=your-huggingface-token-here
AI_MODEL=microsoft/DialoGPT-medium
AI_MAX_TOKENS=1000
AI_TEMPERATURE=0.7
```

#### **Option C: GPT4All (Local)**

**Installation:**
```bash
pip install gpt4all
```

**Environment Variables:**
```env
AI_MODEL=gpt4all-falcon-q4_0
AI_MAX_TOKENS=1000
AI_TEMPERATURE=0.7
```

### **5. Email Configuration**

#### **Option A: Gmail (Free)**

**Setup:**
1. Enable 2-Factor Authentication on your Google account
2. Generate App Password:
   - Go to [Google Account Settings](https://myaccount.google.com/)
   - Security → 2-Step Verification → App passwords
   - Generate password for "Mail"
   - Use this 16-character password (not your regular password)

**Environment Variables:**
```env
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-16-character-app-password
MAIL_FROM=your-email@gmail.com
MAIL_PORT=587
MAIL_SERVER=smtp.gmail.com
MAIL_TLS=True
MAIL_SSL=False
```

#### **Option B: SendGrid (Free Tier)**

**Setup:**
1. Create account at [SendGrid](https://sendgrid.com/)
2. Verify your email address
3. Generate API key from Settings → API Keys

**Environment Variables:**
```env
MAIL_USERNAME=apikey
MAIL_PASSWORD=your-sendgrid-api-key
MAIL_FROM=your-verified-email@domain.com
MAIL_PORT=587
MAIL_SERVER=smtp.sendgrid.net
MAIL_TLS=True
MAIL_SSL=False
```

#### **Option C: Mailgun (Free Tier)**

**Setup:**
1. Create account at [Mailgun](https://www.mailgun.com/)
2. Verify your domain
3. Get SMTP credentials

**Environment Variables:**
```env
MAIL_USERNAME=postmaster@your-domain.mailgun.org
MAIL_PASSWORD=your-mailgun-password
MAIL_FROM=noreply@your-domain.com
MAIL_PORT=587
MAIL_SERVER=smtp.mailgun.org
MAIL_TLS=True
MAIL_SSL=False
```

### **6. Application Configuration**

**Environment Variables:**
```env
APP_NAME=AureliaHR Backend
APP_VERSION=1.0.0
DEBUG=True
ENVIRONMENT=development
```

### **7. CORS Configuration**

**Environment Variables:**
```env
ALLOWED_ORIGINS=["http://localhost:3000", "http://localhost:8080", "http://localhost:8000"]
ALLOWED_METHODS=["GET", "POST", "PUT", "DELETE", "PATCH"]
ALLOWED_HEADERS=["*"]
```

## 🔄 Open Source Alternatives Summary

### **✅ What's Already Open Source:**
- **FastAPI** - Web framework
- **PostgreSQL** - Database
- **Redis** - Cache and message broker
- **Celery** - Background tasks
- **SQLAlchemy** - ORM
- **JWT** - Authentication
- **Pytest** - Testing

### **🔄 Replaced Non-Open Source Components:**

| Original | Open Source Alternative | Status |
|----------|------------------------|--------|
| Ollama + Llama2 | Local LLM | ✅ Implemented |

## 📋 Complete .env File Example

```env
# Database Configuration
DATABASE_URL=postgresql://aureliahr_user:aureliahr_password@localhost:5432/aureliahr_db
DATABASE_URL_TEST=postgresql://aureliahr_user:aureliahr_password@localhost:5432/aureliahr_test_db

# Redis Configuration
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# JWT Configuration
SECRET_KEY=abc123def456ghi789jkl012mno345pqr678stu901vwx234yz
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# AI/LLM Configuration (Open Source - Ollama)
OLLAMA_BASE_URL=http://localhost:11434
AI_MODEL=llama2
AI_MAX_TOKENS=1000
AI_TEMPERATURE=0.7

# Email Configuration (Gmail)
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-16-character-app-password
MAIL_FROM=your-email@gmail.com
MAIL_PORT=587
MAIL_SERVER=smtp.gmail.com
MAIL_TLS=True
MAIL_SSL=False

# Application Configuration
APP_NAME=AureliaHR Backend
APP_VERSION=1.0.0
DEBUG=True
ENVIRONMENT=development

# Security Configuration
ENCRYPTION_KEY=xyz789abc123def456ghi789jkl012mno345pqr678stu
BCRYPT_ROUNDS=12

# CORS Configuration
ALLOWED_ORIGINS=["http://localhost:3000", "http://localhost:8080", "http://localhost:8000"]
ALLOWED_METHODS=["GET", "POST", "PUT", "DELETE", "PATCH"]
ALLOWED_HEADERS=["*"]
```

## 🚀 Starting the Application

### **Method 1: Using Docker (Recommended)**
```bash
# Copy environment file
cp env.example .env
# Edit .env with your values

# Start all services
docker-compose up -d

# Check status
docker-compose ps
```

### **Method 2: Manual Setup**
```bash
# Terminal 1 - FastAPI
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2 - Celery Worker
celery -A app.workflows.tasks worker --loglevel=info

# Terminal 3 - Celery Beat (Optional)
celery -A app.workflows.tasks beat --loglevel=info
```

## 🧪 Testing the Setup

### **Test Database Connection:**
```bash
python3 -c "
from config.database import engine
from sqlalchemy import text
with engine.connect() as conn:
    result = conn.execute(text('SELECT 1'))
    print('✅ Database OK')
"
```

### **Test Redis Connection:**
```bash
python3 -c "
import redis
r = redis.Redis(host='localhost', port=6379, db=0)
r.ping()
print('✅ Redis OK')
"
```

### **Test Ollama Connection:**
```bash
python3 -c "
import requests
response = requests.get('http://localhost:11434/api/tags')
print('✅ Ollama OK' if response.status_code == 200 else '❌ Ollama Failed')
"
```

### **Test Email Configuration:**
```bash
python3 -c "
from app.services.notification import notification_service
import asyncio
async def test_email():
    result = await notification_service.send_email(
        'test@example.com',
        'Test Subject',
        'Test message'
    )
    print('✅ Email OK' if result else '❌ Email Failed')
asyncio.run(test_email())
"
```

## 🔐 Default Credentials

- **Admin Email**: admin@aureliahr.com
- **Admin Password**: password123
- **Database User**: aureliahr_user
- **Database Password**: aureliahr_password

## 📚 Access Points

- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Celery Flower**: http://localhost:5555 (if running)
- **Ollama API**: http://localhost:11434

## 🆘 Troubleshooting

### **Common Issues:**

1. **Database Connection Failed**
   - Check if PostgreSQL is running: `brew services list | grep postgresql`
   - Verify credentials in .env file
   - Check database exists: `psql -l | grep aureliahr`

2. **Redis Connection Failed**
   - Check if Redis is running: `brew services list | grep redis`
   - Test connection: `redis-cli ping`

3. **Ollama Not Working**
   - Check if Ollama is running: `ps aux | grep ollama`
   - Verify model is downloaded: `ollama list`
   - Test API: `curl http://localhost:11434/api/tags`

4. **Email Not Sending**
   - Verify Gmail app password (not regular password)
   - Check 2FA is enabled
   - Test with different email provider

5. **Permission Errors**
   - Make setup script executable: `chmod +x setup.sh`
   - Run with sudo if needed for system packages

## 🎉 Success!

Once everything is configured, you'll have a **100% open-source** AureliaHR backend with:
- ✅ Local AI (Ollama + Llama2)
- ✅ Secure authentication
- ✅ Encrypted sensitive data
- ✅ Automated workflows
- ✅ Email notifications
- ✅ Comprehensive audit logging

**Happy coding! 🚀**

