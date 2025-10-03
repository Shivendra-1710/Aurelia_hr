# 🏢 AureliaHR Virtual HR System

A comprehensive, open-source Human Resources Management System with AI-powered assistance, built with FastAPI, PostgreSQL, and Ollama.

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14+-blue.svg)
![Ollama](https://img.shields.io/badge/Ollama-llama3.2-orange.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🌟 Features

### 🤖 **AI-Powered HR Assistant**
- **100% Open Source** - No external API dependencies
- **Ollama Integration** - Local LLM with llama3.2 model
- **Smart Workflows** - Automatic workflow triggering based on queries
- **Conversation History** - Persistent AI interaction logs
- **Context-Aware Responses** - Personalized HR assistance

### 👥 **Employee Management**
- Complete employee profiles and management
- Role-based access control (Employee, Manager, HR, Admin)
- Department and role management
- Leave balance tracking
- Profile updates and management

### 🏖️ **Leave Management System**
- Submit and track leave requests
- Manager approval workflows
- Leave balance calculations
- Multiple leave types (Annual, Sick, Personal)
- Automated notifications

### 💰 **Payroll Management**
- Comprehensive payroll processing
- Salary calculations with overtime and bonuses
- Deduction management
- Payslip generation
- Payroll history and analytics

### 📝 **Grievance Management**
- Submit and track grievances
- Priority-based categorization
- HR assignment and resolution
- Status tracking and updates
- Confidential handling

### 📧 **Notification System**
- Email notifications for all workflows
- Template-based messaging
- Bulk notification support
- Automated workflow notifications

### 🔐 **Security & Compliance**
- JWT-based authentication
- Role-based permissions
- Data encryption
- Comprehensive audit logging
- CORS protection

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- PostgreSQL 14+
- Redis
- Ollama (for AI features)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/aureliahr.git
   cd aureliahr
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

5. **Install and configure Ollama**
   ```bash
   # Install Ollama (macOS)
   brew install ollama
   
   # Start Ollama service
   ollama serve
   
   # Pull the AI model
   ollama pull llama3.2
   ```

6. **Set up database**
   ```bash
   # Start PostgreSQL and Redis
   # Update DATABASE_URL in .env
   
   # Run database migrations
   python -m alembic upgrade head
   ```

7. **Run the application**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

8. **Access the API**
   - API Documentation: http://localhost:8000/docs
   - Health Check: http://localhost:8000/health

## 🔧 Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
# Database Configuration
DATABASE_URL=postgresql://username:password@localhost:5432/aureliahr_db

# Redis Configuration
REDIS_URL=redis://localhost:6379/0

# JWT Configuration
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# AI/LLM Configuration (Open Source Only)
OLLAMA_BASE_URL=http://localhost:11434
AI_MODEL=llama3.2
AI_MAX_TOKENS=1000
AI_TEMPERATURE=0.7

# Email Configuration
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
MAIL_FROM=your-email@gmail.com
MAIL_PORT=587
MAIL_SERVER=smtp.gmail.com
```

### Default Login Credentials
- **Email**: admin@aureliahr.com
- **Password**: admin123

## 📚 API Documentation

### Authentication Endpoints
- `POST /auth/login` - User login
- `GET /auth/me` - Get current user info
- `POST /auth/refresh` - Refresh token
- `POST /auth/logout` - User logout

### AI Interaction Endpoints
- `POST /ai/chat` - Chat with AI assistant
- `GET /ai/history` - Get conversation history
- `GET /ai/my-sessions` - Get user sessions
- `GET /ai/analytics` - AI usage analytics (HR/Admin)

### Employee Management
- `GET /employees/profile` - Get own profile
- `PUT /employees/profile` - Update profile
- `GET /employees/leave-balance` - Get leave balance
- `GET /employees/` - Get all employees (Admin/HR)

### Leave Management
- `POST /leaves/` - Submit leave request
- `GET /leaves/my-leaves` - Get own leave requests
- `POST /leaves/{id}/approve` - Approve leave (Manager)

### Payroll Management
- `GET /payroll/my-payroll` - Get own payroll
- `GET /payroll/all` - Get all payroll (HR/Admin)
- `POST /payroll/` - Create payroll (HR/Admin)

### Grievance Management
- `POST /grievances/` - Submit grievance
- `GET /grievances/my-grievances` - Get own grievances
- `GET /grievances/all` - Get all grievances (HR/Admin)

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/test_auth.py
```

## 🐳 Docker Support

Run with Docker Compose:

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 📊 System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   FastAPI       │    │   Ollama AI     │
│   (React/Vue)   │◄──►│   Backend       │◄──►│   llama3.2      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                        ┌─────────────────┐
                        │   PostgreSQL    │
                        │   Database      │
                        └─────────────────┘
                                │
                                ▼
                        ┌─────────────────┐
                        │     Redis       │
                        │   Cache/Queue   │
                        └─────────────────┘
```

## 🔒 Security Features

- **JWT Authentication** - Secure token-based authentication
- **Role-Based Access Control** - Granular permission system
- **Data Encryption** - Sensitive data encryption
- **Audit Logging** - Complete activity tracking
- **CORS Protection** - Cross-origin request security
- **Input Validation** - Comprehensive input sanitization

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **FastAPI** - Modern, fast web framework for building APIs
- **Ollama** - Local LLM server for AI capabilities
- **PostgreSQL** - Robust relational database
- **Redis** - In-memory data structure store
- **SQLAlchemy** - Python SQL toolkit and ORM

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the [Configuration Guide](CONFIGURATION_GUIDE.md)
- Review the API documentation at `/docs`

## 🚀 Roadmap

- [ ] Frontend React/Vue.js application
- [ ] Mobile app integration
- [ ] Advanced AI features
- [ ] Multi-tenant support
- [ ] Advanced reporting and analytics
- [ ] Integration with external HR systems

---

**Made with ❤️ for the open-source community**
