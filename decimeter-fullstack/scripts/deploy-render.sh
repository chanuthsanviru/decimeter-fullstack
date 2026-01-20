#!/bin/bash

# Decimeter Render Deployment Script
echo "🚀 Decimeter Render Deployment Helper"
echo "====================================="

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "\n${YELLOW}📋 PREREQUISITES CHECKLIST:${NC}"
echo "✅ GitHub repository with your code"
echo "✅ Render account (https://render.com)"
echo "✅ Frontend hosting ready (Netlify/Vercel)"

echo -e "\n${GREEN}📝 STEP 1: Prepare Your Code${NC}"
echo "1. Update frontend/js/auth-helper.js:"
echo "   - Set BASE_URL to your Render backend URL"
echo "   - Example: https://decimeter-backend.onrender.com/api"
echo ""
echo "2. Push all changes to GitHub:"
echo "   git add ."
echo "   git commit -m 'Ready for Render deployment'"
echo "   git push origin main"

echo -e "\n${GREEN}📝 STEP 2: Create PostgreSQL Database on Render${NC}"
echo "1. Go to https://dashboard.render.com"
echo "2. Click 'New +' → 'PostgreSQL'"
echo "3. Configure:"
echo "   - Name: decimeter-db"
echo "   - Database: decimeter_prod"
echo "   - User: decimeter_user"
echo "   - Region: Choose closest to your users"
echo "4. Click 'Create Database'"
echo "5. Copy the 'External Database URL' (save it!)"

echo -e "\n${GREEN}📝 STEP 3: Deploy Backend to Render${NC}"
echo "1. In Render Dashboard, click 'New +' → 'Web Service'"
echo "2. Connect your GitHub repository"
echo "3. Configure the service:"
echo "   - Name: decimeter-backend"
echo "   - Environment: Python 3"
echo "   - Region: Same as database"
echo "   - Branch: main"
echo "   - Build Command: pip install -r requirements.txt"
echo "   - Start Command: gunicorn app:app"
echo ""
echo "4. ${YELLOW}CRITICAL: Add Environment Variables:${NC}"
cat << 'EOF'
KEY                     VALUE
----------------------- -------------------------------------------------
FLASK_ENV              production
SECRET_KEY             $(openssl rand -hex 32)
JWT_SECRET_KEY         $(openssl rand -hex 32)
DATABASE_URL           <paste-your-database-url-here>
CORS_ORIGINS           https://your-frontend.netlify.app,http://localhost:5500
EOF

echo ""
echo "5. Click 'Create Web Service'"
echo "6. Wait for deployment (5-10 minutes)"

echo -e "\n${GREEN}📝 STEP 4: Initialize Database${NC}"
echo "1. Wait for backend deployment to complete"
echo "2. Get your backend URL (e.g., https://decimeter-backend.onrender.com)"
echo "3. Seed the products database:"
echo "   curl -X POST https://decimeter-backend.onrender.com/api/seed-products"
echo ""
echo "4. Verify health check:"
echo "   curl https://decimeter-backend.onrender.com/api/health"

echo -e "\n${GREEN}📝 STEP 5: Deploy Frontend${NC}"
echo "1. Upload frontend/ folder to:"
echo "   - Netlify (drag & drop)"
echo "   - Vercel"
echo "   - GitHub Pages"
echo "   - Render Static Site"
echo ""
echo "2. Get your frontend URL"
echo "3. Update CORS_ORIGINS in Render:"
echo "   - Go to your backend service on Render"
echo "   - Click 'Environment'"
echo "   - Update CORS_ORIGINS with your frontend URL"
echo "   - Example: https://decimeter.netlify.app"
echo "   - Click 'Save Changes'"

echo -e "\n${GREEN}📝 STEP 6: Test Your Deployment${NC}"
echo "1. Open frontend in browser"
echo "2. Test registration/login"
echo "3. Add items to cart"
echo "4. Complete checkout"
echo ""
echo "API Endpoints to test:"
echo "  - https://decimeter-backend.onrender.com/api/health"
echo "  - https://decimeter-backend.onrender.com/api/products/"
echo "  - https://decimeter-backend.onrender.com/api/products/1"

echo -e "\n${GREEN}🎉 DEPLOYMENT COMPLETE!${NC}"
echo ""
echo "Frontend URL: https://your-frontend.netlify.app"
echo "Backend URL:  https://decimeter-backend.onrender.com"
echo "API Docs:     https://decimeter-backend.onrender.com/api/health"

echo -e "\n${YELLOW}🔧 TROUBLESHOOTING:${NC}"
echo "1. Database connection issues:"
echo "   - Check DATABASE_URL format (postgresql:// not postgres://)"
echo "   - Wait for database to be fully provisioned"
echo ""
echo "2. CORS errors:"
echo "   - Update CORS_ORIGINS with exact frontend URL"
echo "   - Include protocol (https://)"
echo ""
echo "3. Application errors:"
echo "   - Check Render logs: Render Dashboard → Your Service → Logs"
echo "   - Verify all environment variables are set"
echo ""
echo "4. Slow initial load:"
echo "   - Render free tier spins down after inactivity"
echo "   - First request may take 30-60 seconds"