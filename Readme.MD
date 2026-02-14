# 🏠 TenantGuard - AI-Powered Tenant Rights Assistant

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0+-green.svg)
![MySQL](https://img.shields.io/badge/MySQL-8.0+-orange.svg)
![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

**TenantGuard** is an intelligent chatbot application that helps tenants understand their rights, navigate housing laws, and find answers to rental-related questions using AI-powered document retrieval and natural language processing.

---

## 📋 Table of Contents

- [Features](#-features)
- [Demo](#-demo)
- [Tech Stack](#-tech-stack)
- [Architecture](#-architecture)
- [Prerequisites](#-prerequisites)
- [Installation](#-installation)
  - [Option 1: Docker (Recommended)](#option-1-docker-recommended)
  - [Option 2: Manual Setup](#option-2-manual-setup)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [Project Structure](#-project-structure)
- [API Documentation](#-api-documentation)
- [Development](#-development)
- [Deployment](#-deployment)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)
- [License](#-license)
- [Contact](#-contact)

---

## ✨ Features

### Core Features
- 🤖 **AI-Powered Chat Interface** - Natural language conversations about tenant rights
- 📚 **RAG (Retrieval Augmented Generation)** - Retrieves relevant information from uploaded documents
- 📄 **Document Upload** - Upload PDFs to expand the knowledge base
- 💾 **Conversation History** - Save and resume previous conversations
- 🔐 **User Authentication** - Secure login and registration system
- 🔄 **Password Reset** - Email-based password recovery
- 👤 **User Profiles** - Track conversations and uploaded documents
- 📊 **Document Management** - View and delete uploaded documents

### Technical Features
- 🎯 **Vector Search** - Pinecone-powered semantic search
- 🧠 **OpenAI Integration** - GPT-4 for intelligent responses
- 🗄️ **MySQL Database** - Reliable data persistence
- 🐳 **Docker Support** - Easy deployment with containers
- 📱 **Responsive Design** - Works on desktop and mobile
- ⚡ **Real-time Updates** - WebSocket-like streaming responses

---

## 🎥 Demo

### Screenshots

**Login Page**
```
┌─────────────────────────────────┐
│     TenantGuard                 │
│                                 │
│  Email: ________________        │
│  Password: _____________        │
│                                 │
│  [Login] [Register]             │
└─────────────────────────────────┘
```

**Chat Interface**
```
┌──────────────────────────────────────────┐
│ TenantGuard Chat                         │
├──────────────────────────────────────────┤
│                                          │
│ User: Can my landlord enter without     │
│       notice?                            │
│                                          │
│ Assistant: According to tenant rights    │
│ laws, landlords must provide 24-48       │
│ hours notice before entering...          │
│                                          │
│ [Type your question...]                  │
└──────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

### Backend
- **Python 3.11+** - Core programming language
- **Flask 3.0** - Web framework
- **MySQL 8.0** - Relational database
- **OpenAI API** - GPT-4 for chat responses
- **Pinecone** - Vector database for semantic search

### Frontend
- **HTML5 & CSS3** - Structure and styling
- **JavaScript (ES6+)** - Client-side logic
- **Font Awesome** - Icons

### DevOps
- **Docker & Docker Compose** - Containerization
- **Git** - Version control

### Key Libraries
```
flask==3.0.0
flask-cors==4.0.0
mysql-connector-python==8.2.0
pinecone-client==2.2.4
PyPDF2==3.0.1
python-dotenv==1.0.0
werkzeug==3.0.1
```

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Client Browser                        │
│                  (HTML/CSS/JavaScript)                   │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│                   Flask Application                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │   Auth       │  │   Chat       │  │   Upload     │ │
│  │   Routes     │  │   Routes     │  │   Handler    │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
└────────┬──────────────────┬──────────────────┬─────────┘
         │                  │                  │
         ▼                  ▼                  ▼
┌────────────────┐  ┌────────────────┐  ┌────────────────┐
│  MySQL         │  │  OpenAI API    │  │  Pinecone      │
│  Database      │  │  (GPT-4)       │  │  Vector DB     │
└────────────────┘  └────────────────┘  └────────────────┘
```

### Data Flow

1. **User asks question** → Frontend sends to Flask
2. **Flask receives query** → Generates embedding via OpenAI
3. **Searches Pinecone** → Retrieves relevant document chunks
4. **Sends to GPT-4** → Context + Question
5. **Returns answer** → Streams back to user
6. **Saves to MySQL** → Conversation history

---

## 📦 Prerequisites

### Required
- **Python 3.11+** - [Download](https://www.python.org/downloads/)
- **MySQL 8.0+** - [Download](https://dev.mysql.com/downloads/)
- **Git** - [Download](https://git-scm.com/downloads)

### API Keys (Free Tier Available)
- **OpenAI API Key** - [Get it here](https://platform.openai.com/api-keys)
- **Pinecone API Key** - [Get it here](https://app.pinecone.io/)

### Optional (for Docker)
- **Docker Desktop** - [Download](https://www.docker.com/products/docker-desktop)

---

## 🚀 Installation

### Option 1: Docker (Recommended)

**Perfect for:** Quick setup, isolated environment, deployment

#### Step 1: Clone Repository
```bash
git clone https://github.com/yourusername/tenant-guard.git
cd tenant-guard
```

#### Step 2: Configure Environment
```bash
# Copy environment template
cp .env.example .env

# Edit .env with your API keys
notepad .env  # Windows
nano .env     # Mac/Linux
```

Add your API keys:
```env
OPENAI_API_KEY=sk-your-key-here
PINECONE_API_KEY=your-key-here
MYSQL_PASSWORD=your-secure-password
```

#### Step 3: Start with Docker
```bash
# Start all services
docker compose up -d

# Check status
docker compose ps

# View logs
docker compose logs -f
```

#### Step 4: Access Application
Open browser: **http://localhost:5000**

---

### Option 2: Manual Setup

**Perfect for:** Development, customization, learning

#### Step 1: Clone Repository
```bash
git clone https://github.com/yourusername/tenant-guard.git
cd tenant-guard
```

#### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

#### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

#### Step 4: Setup MySQL Database
```bash
# Start MySQL service
# Windows: Start from Services
# Mac: brew services start mysql
# Linux: sudo systemctl start mysql

# Create database
mysql -u root -p
CREATE DATABASE tenantguard_db;
exit;

# Initialize schema
python setup_db.py
```

#### Step 5: Configure Environment
```bash
# Option A: Use .env file
cp .env.example .env
# Edit with your settings

# Option B: Use config.ini (legacy)
# Edit config.ini with your settings
```

#### Step 6: Run Application
```bash
python app.py
```

#### Step 7: Access Application
Open browser: **http://localhost:5000**

---

## ⚙️ Configuration

### Environment Variables (.env)

```env
# Flask Configuration
FLASK_ENV=development              # development or production
FLASK_DEBUG=1                      # 1 for debug, 0 for production
SECRET_KEY=your-secret-key-here    # Change in production!

# MySQL Configuration
MYSQL_HOST=localhost               # Database host
MYSQL_PORT=3306                    # Database port
MYSQL_USER=root                    # Database user
MYSQL_PASSWORD=your-password       # Database password
MYSQL_DATABASE=tenantguard_db      # Database name

# OpenAI Configuration
OPENAI_API_KEY=sk-your-key         # Your OpenAI API key
OPENAI_MODEL=gpt-4o-mini           # Model to use
OPENAI_EMBEDDING_MODEL=text-embedding-3-small

# Pinecone Configuration
PINECONE_API_KEY=your-key          # Your Pinecone API key
PINECONE_INDEX_NAME=default        # Index name
PINECONE_ENVIRONMENT=us-east-1     # Pinecone environment

# Application Settings
APP_PORT=5000                      # Port to run on
CHUNK_SIZE=500                     # Text chunk size
CHUNK_OVERLAP=50                   # Chunk overlap
TOP_K_RESULTS=5                    # Number of results to retrieve
```

### Configuration Files

**config.ini** (Alternative to .env)
```ini
[FLASK]
SECRET_KEY = your-secret-key
ENV = development

[MYSQL]
HOST = 127.0.0.1
PORT = 3306
USER = root
PASSWORD = your-password
DATABASE = tenantguard_db

[OPENAI]
API_KEY = sk-your-key
MODEL = gpt-4o-mini

[PINECONE]
API_KEY = your-key
INDEX_NAME = default
```

---

## 💻 Usage

### Creating an Account

1. Navigate to http://localhost:5000
2. Click "Register"
3. Fill in your details:
   - Name
   - Email
   - Password
4. Click "Create Account"

### Starting a Chat

1. Log in to your account
2. Type your question in the chat box
3. Press Enter or click Send
4. Wait for AI response
5. Continue the conversation

### Uploading Documents

1. Click "Documents" in navigation
2. Click "Upload Document"
3. Select a PDF file (max 10MB)
4. Wait for processing
5. Document is now searchable in chat

### Managing Conversations

1. **New Chat** - Click "New Chat" button
2. **View History** - Click on previous conversations in sidebar
3. **Delete Chat** - Click trash icon next to conversation
4. **Archive** - Mark conversations as inactive

### User Profile

1. Click profile icon
2. View statistics:
   - Total conversations
   - Documents uploaded
3. Delete account (permanent!)

---

## 📁 Project Structure

```
tenant-guard/
├── 📄 app.py                      # Main Flask application
├── 📄 config.py                   # Configuration loader
├── 📄 health_check.py             # Health check endpoints
│
├── 📁 static/                     # Static files
│   ├── style.css                  # Main stylesheet
│   ├── style_auth.css             # Auth page styles
│   ├── app.js                     # Main JavaScript
│   └── auth.js                    # Auth JavaScript
│
├── 📁 templates/                  # HTML templates
│   ├── index.html                 # Chat interface
│   ├── login.html                 # Login page
│   ├── profile.html               # User profile
│   └── documents.html             # Document management
│
├── 📁 modules/                    # Backend modules
│   ├── mysql_db.py                # Database operations
│   ├── pinecone_db.py             # Vector database
│   ├── ai_service.py              # OpenAI integration
│   └── upload_handler.py          # File upload processing
│
├── 📁 documents/                  # Document storage
│   ├── handbooks/                 # Pre-loaded documents
│   └── uploads/                   # User uploads
│
├── 📄 schema.sql                  # Database schema
├── 📄 requirements.txt            # Python dependencies
├── 📄 .env.example                # Environment template
├── 📄 config.ini.example          # Config template
│
├── 🐳 Dockerfile                  # Docker image definition
├── 🐳 docker-compose.yml          # Docker orchestration
├── 📄 .dockerignore               # Docker ignore rules
│
├── 📄 setup_db.py                 # Database setup script
├── 📄 reset_db.py                 # Database reset script
├── 📄 upload_docs.py              # Bulk document uploader
│
├── 📄 README.md                   # This file
├── 📄 LICENSE                     # MIT License
└── 📄 .gitignore                  # Git ignore rules
```

---

## 🔌 API Documentation

### Authentication Endpoints

#### Register User
```http
POST /api/register
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "securepassword"
}

Response: 200 OK
{
  "message": "Account created successfully"
}
```

#### Login
```http
POST /api/login
Content-Type: application/json

{
  "email": "john@example.com",
  "password": "securepassword"
}

Response: 200 OK
{
  "message": "Login successful"
}
```

#### Logout
```http
POST /api/logout

Response: 200 OK
{
  "message": "Logged out successfully"
}
```

### Chat Endpoints

#### Send Message
```http
POST /api/chat
Content-Type: application/json

{
  "session_id": "uuid-here",
  "message": "Can my landlord evict me without notice?"
}

Response: 200 OK
{
  "response": "According to tenant rights...",
  "sources": [
    {
      "text": "Relevant document chunk",
      "source": "tenant_handbook.pdf"
    }
  ]
}
```

#### Get Chat History
```http
GET /api/chat-history?session_id=uuid-here

Response: 200 OK
{
  "messages": [
    {
      "role": "user",
      "content": "Question here",
      "timestamp": "2026-02-08T10:00:00"
    },
    {
      "role": "assistant",
      "content": "Answer here",
      "timestamp": "2026-02-08T10:00:05"
    }
  ]
}
```

### Document Endpoints

#### Upload Document
```http
POST /api/upload
Content-Type: multipart/form-data

file: [PDF file]

Response: 200 OK
{
  "message": "File uploaded successfully",
  "upload_id": "uuid-here",
  "filename": "document.pdf"
}
```

#### Get User Documents
```http
GET /api/documents

Response: 200 OK
{
  "documents": [
    {
      "upload_id": "uuid",
      "filename": "lease.pdf",
      "upload_date": "2026-02-08",
      "status": "completed"
    }
  ]
}
```

#### Delete Document
```http
DELETE /api/documents/:upload_id

Response: 200 OK
{
  "message": "Document deleted successfully"
}
```

---

## 🔧 Development

### Running in Development Mode

```bash
# Activate virtual environment
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows

# Set development environment
export FLASK_ENV=development  # Mac/Linux
set FLASK_ENV=development     # Windows

# Run with auto-reload
python app.py
```

### Database Operations

```bash
# Create/update schema
python setup_db.py

# Reset database (deletes all data!)
python reset_db.py

# Upload sample documents
python upload_docs.py
```

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=. --cov-report=html
```

### Code Style

```bash
# Install linters
pip install black flake8

# Format code
black .

# Check style
flake8 .
```

---

## 🌐 Deployment

### Docker Deployment

#### Build and Deploy
```bash
# Build images
docker compose build

# Start services
docker compose up -d

# Scale application
docker compose up -d --scale app=3
```

#### Production Configuration
```yaml
# docker-compose.prod.yml
services:
  app:
    environment:
      - FLASK_ENV=production
      - FLASK_DEBUG=0
    deploy:
      replicas: 3
      resources:
        limits:
          cpus: '2'
          memory: 2G
```

### Cloud Deployment

#### AWS (EC2 + RDS)
1. Launch EC2 instance (Ubuntu 22.04)
2. Create RDS MySQL instance
3. Install Docker on EC2
4. Clone repository
5. Configure environment variables
6. Run `docker compose up -d`

#### DigitalOcean (Droplet)
1. Create Droplet (Docker image)
2. SSH into droplet
3. Clone repository
4. Configure environment
5. Run `docker compose up -d`

#### Heroku
```bash
# Install Heroku CLI
# Login
heroku login

# Create app
heroku create tenant-guard

# Set environment variables
heroku config:set OPENAI_API_KEY=your-key
heroku config:set PINECONE_API_KEY=your-key

# Deploy
git push heroku main
```

---

## 🐛 Troubleshooting

### Common Issues

#### Database Connection Failed
```
Error: Can't connect to MySQL server
```
**Solution:**
- Check MySQL is running: `systemctl status mysql` (Linux)
- Verify credentials in .env file
- Check firewall settings
- Ensure database exists: `CREATE DATABASE tenantguard_db;`

#### Port Already in Use
```
Error: Address already in use (Port 5000)
```
**Solution:**
```bash
# Find process using port
lsof -i :5000        # Mac/Linux
netstat -ano | findstr :5000  # Windows

# Kill process
kill -9 <PID>        # Mac/Linux
taskkill /PID <PID> /F  # Windows

# Or change port in .env
APP_PORT=5001
```

#### Docker Container Won't Start
```
Error: unable to get image
```
**Solution:**
- Ensure Docker Desktop is running
- Check Docker logs: `docker compose logs`
- Rebuild images: `docker compose build --no-cache`
- Check disk space: `docker system df`

#### OpenAI API Errors
```
Error: Invalid API key
```
**Solution:**
- Verify API key is correct
- Check API key has credits
- Ensure key starts with `sk-`
- Test key at https://platform.openai.com/playground

#### Pinecone Connection Issues
```
Error: Pinecone initialization failed
```
**Solution:**
- Verify API key is correct
- Check index name matches
- Ensure index is created in Pinecone dashboard
- Verify environment region

### Debug Mode

Enable detailed error messages:
```env
FLASK_DEBUG=1
FLASK_ENV=development
```

View logs:
```bash
# Docker
docker compose logs -f app

# Manual
python app.py  # Errors printed to console
```

---

## 🤝 Contributing

We welcome contributions! Here's how you can help:

### Reporting Bugs

1. Check existing issues first
2. Create a new issue with:
   - Clear title and description
   - Steps to reproduce
   - Expected vs actual behavior
   - Screenshots if applicable
   - Your environment (OS, Python version, etc.)

### Suggesting Features

1. Open an issue with `[Feature Request]` tag
2. Describe the feature and use case
3. Explain why it would be valuable

### Submitting Pull Requests

1. **Fork the repository**
2. **Create a feature branch**
   ```bash
   git checkout -b feature/amazing-feature
   ```
3. **Make your changes**
4. **Test thoroughly**
5. **Commit with clear messages**
   ```bash
   git commit -m "Add amazing feature"
   ```
6. **Push to your fork**
   ```bash
   git push origin feature/amazing-feature
   ```
7. **Open a Pull Request**

### Development Guidelines

- Follow PEP 8 style guide
- Write clear commit messages
- Add tests for new features
- Update documentation
- Keep PRs focused and small

---

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

```
MIT License

Copyright (c) 2026 TenantGuard

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 📞 Contact

### Project Maintainer
- **Name:** Your Name
- **Email:** your.email@example.com
- **GitHub:** [@yourusername](https://github.com/yourusername)

### Links
- **GitHub Repository:** https://github.com/yourusername/tenant-guard
- **Issues:** https://github.com/yourusername/tenant-guard/issues
- **Discussions:** https://github.com/yourusername/tenant-guard/discussions

### Support
- 📧 Email: support@tenantguard.com
- 💬 Discord: [Join our community](https://discord.gg/tenantguard)
- 🐦 Twitter: [@tenantguard](https://twitter.com/tenantguard)

---

## 🙏 Acknowledgments

- **OpenAI** - For GPT-4 API
- **Pinecone** - For vector database
- **Flask** - For the amazing web framework
- **Docker** - For containerization
- **Contributors** - For making this project better

---

## 📊 Stats

![GitHub stars](https://img.shields.io/github/stars/yourusername/tenant-guard?style=social)
![GitHub forks](https://img.shields.io/github/forks/yourusername/tenant-guard?style=social)
![GitHub issues](https://img.shields.io/github/issues/yourusername/tenant-guard)
![GitHub pull requests](https://img.shields.io/github/issues-pr/yourusername/tenant-guard)

---

## 🗺️ Roadmap

### Version 2.0 (Q2 2026)
- [ ] Multi-language support (Spanish, French)
- [ ] Voice input/output
- [ ] Mobile app (iOS/Android)
- [ ] Integration with legal databases
- [ ] Automated lease analysis

### Version 2.5 (Q3 2026)
- [ ] AI-powered form filling
- [ ] Calendar integration for important dates
- [ ] Email notifications
- [ ] Advanced analytics dashboard
- [ ] Export conversations to PDF

### Future
- [ ] Multi-tenant support
- [ ] Admin dashboard
- [ ] API for third-party integrations
- [ ] Blockchain-based document verification
- [ ] Real-time collaboration

---

<div align="center">

**Made with ❤️ by the TenantGuard Team**

⭐ Star us on GitHub if you find this helpful!

[Report Bug](https://github.com/yourusername/tenant-guard/issues) · 
[Request Feature](https://github.com/yourusername/tenant-guard/issues) · 
[Documentation](https://docs.tenantguard.com)

</div>
