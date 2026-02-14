#!/bin/bash
# TenantGuard Docker Setup Script
# Automates first-time setup process

set -e

echo "╔════════════════════════════════════════════╗"
echo "║   TenantGuard Docker Setup Wizard         ║"
echo "╚════════════════════════════════════════════╝"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# ==========================================
# 1. Check Prerequisites
# ==========================================

echo -e "${BLUE}[1/6]${NC} Checking prerequisites..."

# Check Docker
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker is not installed${NC}"
    echo "Please install Docker from: https://docs.docker.com/get-docker/"
    exit 1
fi
echo -e "${GREEN}✓${NC} Docker found: $(docker --version)"

# Check Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}❌ Docker Compose is not installed${NC}"
    echo "Please install Docker Compose from: https://docs.docker.com/compose/install/"
    exit 1
fi
echo -e "${GREEN}✓${NC} Docker Compose found: $(docker-compose --version)"

# Check if Docker is running
if ! docker info &> /dev/null; then
    echo -e "${RED}❌ Docker daemon is not running${NC}"
    echo "Please start Docker Desktop or Docker service"
    exit 1
fi
echo -e "${GREEN}✓${NC} Docker daemon is running"

echo ""

# ==========================================
# 2. Setup Environment File
# ==========================================

echo -e "${BLUE}[2/6]${NC} Setting up environment configuration..."

if [ -f .env ]; then
    echo -e "${YELLOW}⚠${NC}  .env file already exists"
    read -p "Do you want to overwrite it? (y/N): " overwrite
    if [[ ! $overwrite =~ ^[Yy]$ ]]; then
        echo "Keeping existing .env file"
    else
        rm .env
        cp .env.example .env
        echo -e "${GREEN}✓${NC} Created new .env file from template"
    fi
else
    cp .env.example .env
    echo -e "${GREEN}✓${NC} Created .env file from template"
fi

echo ""
echo -e "${YELLOW}📝 You need to configure your API keys in the .env file${NC}"
echo ""

# ==========================================
# 3. Collect API Keys
# ==========================================

echo -e "${BLUE}[3/6]${NC} Configuring API keys..."
echo ""

# OpenAI API Key
read -p "Enter your OpenAI API key (or press Enter to skip): " openai_key
if [ ! -z "$openai_key" ]; then
    if [[ $openai_key == sk-* ]]; then
        sed -i.bak "s|OPENAI_API_KEY=.*|OPENAI_API_KEY=$openai_key|" .env
        echo -e "${GREEN}✓${NC} OpenAI API key configured"
    else
        echo -e "${YELLOW}⚠${NC}  Warning: OpenAI API key should start with 'sk-'"
        sed -i.bak "s|OPENAI_API_KEY=.*|OPENAI_API_KEY=$openai_key|" .env
    fi
else
    echo -e "${YELLOW}⚠${NC}  Skipped OpenAI API key (you can add it later in .env)"
fi

# Pinecone API Key
read -p "Enter your Pinecone API key (or press Enter to skip): " pinecone_key
if [ ! -z "$pinecone_key" ]; then
    sed -i.bak "s|PINECONE_API_KEY=.*|PINECONE_API_KEY=$pinecone_key|" .env
    echo -e "${GREEN}✓${NC} Pinecone API key configured"
else
    echo -e "${YELLOW}⚠${NC}  Skipped Pinecone API key (you can add it later in .env)"
fi

# MySQL Password
read -sp "Enter MySQL root password (or press Enter for default 'tenantguard123'): " mysql_pass
echo ""
if [ ! -z "$mysql_pass" ]; then
    sed -i.bak "s|MYSQL_PASSWORD=.*|MYSQL_PASSWORD=$mysql_pass|" .env
    echo -e "${GREEN}✓${NC} MySQL password configured"
else
    echo -e "${YELLOW}⚠${NC}  Using default MySQL password"
fi

# Secret Key
secret_key=$(openssl rand -hex 32 2>/dev/null || echo "change-this-secret-key-$(date +%s)")
sed -i.bak "s|SECRET_KEY=.*|SECRET_KEY=$secret_key|" .env
echo -e "${GREEN}✓${NC} Generated random secret key"

# Clean up backup file
rm -f .env.bak

echo ""

# ==========================================
# 4. Build Docker Images
# ==========================================

echo -e "${BLUE}[4/6]${NC} Building Docker images..."
echo "This may take several minutes on first run..."
echo ""

docker-compose build

echo -e "${GREEN}✓${NC} Docker images built successfully"
echo ""

# ==========================================
# 5. Start Services
# ==========================================

echo -e "${BLUE}[5/6]${NC} Starting services..."

docker-compose up -d

echo ""
echo "Waiting for services to be ready..."

# Wait for MySQL to be ready
max_wait=60
wait_time=0
while [ $wait_time -lt $max_wait ]; do
    if docker-compose exec -T mysql mysqladmin ping -h localhost -u root -p${MYSQL_PASSWORD:-tenantguard123} &> /dev/null; then
        echo -e "${GREEN}✓${NC} MySQL is ready"
        break
    fi
    echo -n "."
    sleep 2
    wait_time=$((wait_time + 2))
done

if [ $wait_time -ge $max_wait ]; then
    echo -e "${RED}❌ MySQL failed to start within ${max_wait} seconds${NC}"
    echo "Check logs with: docker-compose logs mysql"
    exit 1
fi

# Wait for app to be ready
sleep 5
if curl -s http://localhost:5000/api/health &> /dev/null; then
    echo -e "${GREEN}✓${NC} Application is ready"
else
    echo -e "${YELLOW}⚠${NC}  Application may need more time to start"
    echo "Check status with: docker-compose ps"
fi

echo ""

# ==========================================
# 6. Final Instructions
# ==========================================

echo -e "${BLUE}[6/6]${NC} Setup complete!"
echo ""
echo "╔════════════════════════════════════════════╗"
echo "║          🎉 Setup Successful! 🎉          ║"
echo "╚════════════════════════════════════════════╝"
echo ""
echo -e "${GREEN}Services are running:${NC}"
echo "  • Web App:  http://localhost:5000"
echo "  • MySQL:    localhost:3306"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo "  1. Open http://localhost:5000 in your browser"
echo "  2. Register a new account or use test credentials"
echo "  3. To create test users, run: make db-reset"
echo ""
echo -e "${BLUE}Useful commands:${NC}"
echo "  make logs          - View application logs"
echo "  make down          - Stop all services"
echo "  make restart       - Restart services"
echo "  make help          - Show all commands"
echo ""
echo -e "${YELLOW}To stop services:${NC} docker-compose down"
echo ""

# Check if API keys are set
if grep -q "OPENAI_API_KEY=sk-" .env && grep -q "PINECONE_API_KEY=" .env | grep -v "your-pinecone-key"; then
    echo -e "${GREEN}✓${NC} API keys are configured"
else
    echo -e "${YELLOW}⚠${NC}  Remember to add your API keys to .env file!"
    echo "   Edit: nano .env"
fi

echo ""
echo "📖 Full documentation: README_DOCKER.md"
echo ""