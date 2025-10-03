#!/bin/bash

# AureliaHR Backend Setup Script
# This script helps you set up the environment step by step

echo "🚀 AureliaHR Backend Setup Script"
echo "=================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# Check if running on macOS
if [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macOS"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="Linux"
else
    print_error "Unsupported operating system: $OSTYPE"
    exit 1
fi

print_info "Detected OS: $OS"

# Step 1: Check prerequisites
echo ""
echo "📋 Step 1: Checking Prerequisites"
echo "=================================="

# Check Python
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
    print_status "Python 3 found: $PYTHON_VERSION"
else
    print_error "Python 3 not found. Please install Python 3.11+"
    exit 1
fi

# Check pip
if command -v pip3 &> /dev/null; then
    print_status "pip3 found"
else
    print_error "pip3 not found. Please install pip3"
    exit 1
fi

# Step 2: Install system dependencies
echo ""
echo "📦 Step 2: Installing System Dependencies"
echo "=========================================="

if [[ "$OS" == "macOS" ]]; then
    # Check if Homebrew is installed
    if command -v brew &> /dev/null; then
        print_status "Homebrew found"
    else
        print_warning "Homebrew not found. Installing Homebrew..."
        /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    fi
    
    # Install PostgreSQL
    print_info "Installing PostgreSQL..."
    brew install postgresql
    brew services start postgresql
    
    # Install Redis
    print_info "Installing Redis..."
    brew install redis
    brew services start redis
    
elif [[ "$OS" == "Linux" ]]; then
    print_info "Installing PostgreSQL and Redis on Linux..."
    sudo apt-get update
    sudo apt-get install -y postgresql postgresql-contrib redis-server
    sudo systemctl start postgresql
    sudo systemctl start redis-server
fi

# Step 3: Setup database
echo ""
echo "🗄️  Step 3: Setting up Database"
echo "================================="

# Create database and user
print_info "Creating database and user..."
sudo -u postgres psql -c "CREATE DATABASE aureliahr_db;" 2>/dev/null || true
sudo -u postgres psql -c "CREATE DATABASE aureliahr_test_db;" 2>/dev/null || true
sudo -u postgres psql -c "CREATE USER aureliahr_user WITH PASSWORD 'aureliahr_password';" 2>/dev/null || true
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE aureliahr_db TO aureliahr_user;" 2>/dev/null || true
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE aureliahr_test_db TO aureliahr_user;" 2>/dev/null || true

print_status "Database setup completed"

# Step 4: Install Python dependencies
echo ""
echo "🐍 Step 4: Installing Python Dependencies"
echo "========================================"

print_info "Installing Python packages..."
pip3 install -r requirements.txt

print_status "Python dependencies installed"

# Step 5: Setup environment variables
echo ""
echo "⚙️  Step 5: Setting up Environment Variables"
echo "==========================================="

if [ ! -f .env ]; then
    print_info "Creating .env file from template..."
    cp env.example .env
    
    # Generate secure keys
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
    ENCRYPTION_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32)[:32])")
    
    # Update .env file with generated keys
    if [[ "$OS" == "macOS" ]]; then
        sed -i '' "s/your-super-secret-key-change-in-production-make-it-long-and-random/$SECRET_KEY/" .env
        sed -i '' "s/your-32-character-encryption-key-here/$ENCRYPTION_KEY/" .env
    else
        sed -i "s/your-super-secret-key-change-in-production-make-it-long-and-random/$SECRET_KEY/" .env
        sed -i "s/your-32-character-encryption-key-here/$ENCRYPTION_KEY/" .env
    fi
    
    print_status ".env file created with secure keys"
else
    print_warning ".env file already exists. Skipping creation."
fi

# Step 6: Setup AI Service (Ollama)
echo ""
echo "🤖 Step 6: Setting up AI Service (Ollama)"
echo "========================================"

if command -v ollama &> /dev/null; then
    print_status "Ollama already installed"
else
    print_info "Installing Ollama..."
    curl -fsSL https://ollama.ai/install.sh | sh
fi

# Start Ollama service
print_info "Starting Ollama service..."
ollama serve &
sleep 5

# Pull Llama2 model
print_info "Downloading Llama2 model (this may take a while)..."
ollama pull llama2

print_status "AI service setup completed"

# Step 7: Initialize database
echo ""
echo "🗃️  Step 7: Initializing Database"
echo "================================="

print_info "Creating database tables..."
python3 -c "from config.database import create_tables; create_tables()"

print_info "Seeding database with initial data..."
python3 app/models/seed.py

print_status "Database initialized"

# Step 8: Test the setup
echo ""
echo "🧪 Step 8: Testing the Setup"
echo "============================"

# Test database connection
print_info "Testing database connection..."
python3 -c "
from config.database import engine
from sqlalchemy import text
try:
    with engine.connect() as conn:
        result = conn.execute(text('SELECT 1'))
        print('✅ Database connection successful')
except Exception as e:
    print(f'❌ Database connection failed: {e}')
    exit(1)
"

# Test Redis connection
print_info "Testing Redis connection..."
python3 -c "
import redis
try:
    r = redis.Redis(host='localhost', port=6379, db=0)
    r.ping()
    print('✅ Redis connection successful')
except Exception as e:
    print(f'❌ Redis connection failed: {e}')
    exit(1)
"

# Test Ollama connection
print_info "Testing Ollama connection..."
python3 -c "
import requests
try:
    response = requests.get('http://localhost:11434/api/tags', timeout=5)
    if response.status_code == 200:
        print('✅ Ollama connection successful')
    else:
        print('❌ Ollama connection failed')
        exit(1)
except Exception as e:
    print(f'❌ Ollama connection failed: {e}')
    exit(1)
"

print_status "All tests passed!"

# Step 9: Final instructions
echo ""
echo "🎉 Setup Complete!"
echo "=================="
echo ""
print_status "AureliaHR Backend is ready to use!"
echo ""
echo "📋 Next Steps:"
echo "1. Update your .env file with your email credentials"
echo "2. Start the application:"
echo "   - FastAPI: python3 -m uvicorn app.main:app --reload"
echo "   - Celery Worker: celery -A app.workflows.tasks worker --loglevel=info"
echo "3. Access the API documentation at: http://localhost:8000/docs"
echo ""
echo "🔐 Default Admin Credentials:"
echo "   Email: admin@aureliahr.com"
echo "   Password: password123"
echo ""
echo "📚 For more information, check the README.md file"
echo ""
print_info "Happy coding! 🚀"

