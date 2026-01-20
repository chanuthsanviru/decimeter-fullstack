#!/bin/bash

# Decimeter Local Development Setup
echo "🚀 Setting up Decimeter locally..."

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Check prerequisites
echo -e "${YELLOW}📦 Checking prerequisites...${NC}"

if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is required. Install from python.org${NC}"
    exit 1
fi

if ! command -v pip3 &> /dev/null; then
    echo -e "${RED}❌ pip3 is required. Install with: python3 -m ensurepip${NC}"
    exit 1
fi

# Setup backend
echo -e "${YELLOW}🔧 Setting up backend...${NC}"
cd backend

# Install Python dependencies
echo "Installing Python packages..."
pip3 install -r requirements.txt

# Create .env file
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo -e "${YELLOW}⚠️  Please update backend/.env with your local database credentials${NC}"
fi

# Initialize database
echo "Initializing database..."
export FLASK_APP=app.py
export FLASK_ENV=development

# Check if PostgreSQL is available
if command -v psql &> /dev/null; then
    echo "Creating local database..."
    createdb decimeter_dev 2>/dev/null || echo "Database may already exist"
    
    # Update .env with local database
    sed -i.bak 's|DATABASE_URL=.*|DATABASE_URL=postgresql://localhost/decimeter_dev|' .env
else
    echo -e "${YELLOW}⚠️  PostgreSQL not found. Using SQLite for development${NC}"
    sed -i.bak 's|DATABASE_URL=.*|DATABASE_URL=sqlite:///decimeter.db|' .env
fi

# Initialize migrations
echo "Setting up database migrations..."
flask db init 2>/dev/null || echo "Migrations may already be initialized"
flask db migrate -m "Initial tables"
flask db upgrade

# Seed products
echo "Seeding products..."
curl -X POST http://localhost:5000/api/seed-products 2>/dev/null || \
    echo "Start the backend first with: python3 app.py"

echo -e "${GREEN}✅ Backend setup complete!${NC}"

# Setup frontend
echo -e "\n${YELLOW}🎨 Setting up frontend...${NC}"
cd ../frontend

# Update auth-helper.js for local development
echo "Configuring frontend for local development..."
if [ -f js/auth-helper.js ]; then
    # Ensure it uses local backend
    sed -i.bak "s|http://localhost:5000/api|http://localhost:5000/api|" js/auth-helper.js
fi

echo -e "${GREEN}✅ Frontend setup complete!${NC}"

# Instructions
echo -e "\n${GREEN}🎯 NEXT STEPS:${NC}"
echo "1. Start backend:"
echo "   cd backend && python3 app.py"
echo ""
echo "2. Open frontend:"
echo "   - Use VS Code Live Server extension"
echo "   - Or open frontend/*.html files directly"
echo ""
echo "3. Test API:"
echo "   curl http://localhost:5000/api/health"
echo ""
echo "4. Default test credentials:"
echo "   Email: test@example.com"
echo "   Password: test123"