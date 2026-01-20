#!/bin/bash

# API Test Script for Decimeter
echo "🔍 Testing Decimeter API..."

BASE_URL=${1:-http://localhost:5000/api}

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

test_endpoint() {
    local endpoint=$1
    local method=${2:-GET}
    local data=${3:-}
    
    echo -e "\n${YELLOW}Testing $method $endpoint${NC}"
    
    if [ -n "$data" ]; then
        response=$(curl -s -X $method -H "Content-Type: application/json" -d "$data" "$BASE_URL$endpoint")
    else
        response=$(curl -s -X $method "$BASE_URL$endpoint")
    fi
    
    if echo "$response" | grep -q "error"; then
        echo -e "${RED}❌ Failed${NC}"
    else
        echo -e "${GREEN}✅ Success${NC}"
    fi
    
    echo "$response" | python3 -m json.tool 2>/dev/null || echo "$response"
}

# Test health endpoint
test_endpoint "/health"

# Test products
test_endpoint "/products/"
test_endpoint "/products/1"

# Test registration
test_endpoint "/auth/register" "POST" '{
    "email": "test_'$(date +%s)'@example.com",
    "password": "test123",
    "firstName": "Test",
    "lastName": "User"
}'

echo -e "\n${GREEN}🎯 Manual Testing Required:${NC}"
echo "1. Login with created user"
echo "2. Add items to cart (requires authentication)"
echo "3. Complete checkout"
echo ""
echo "For authenticated tests, use the frontend UI."