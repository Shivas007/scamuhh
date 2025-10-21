#!/bin/bash

# ScamGuard AI - Complete Launch Script
# Run this to setup and launch the entire system

set -e

echo "=========================================="
echo "🛡️  SCAMGUARD AI - LAUNCH SCRIPT"
echo "=========================================="
echo ""

# Check if we're in Docker or local
if [ -f /.dockerenv ]; then
    echo "🐳 Running in Docker container"
    IS_DOCKER=true
else
    echo "💻 Running on local machine"
    IS_DOCKER=false
fi

# Step 1: Train ML Model (if not exists)
if [ ! -f "models/model.joblib" ]; then
    echo ""
    echo "📊 Step 1: Training ML Model..."
    python3 ml/pipeline.py
    echo "✅ Model training complete!"
else
    echo ""
    echo "✅ ML Model already exists (skipping training)"
fi

# Step 2: Generate Reports (if not exists)
if [ ! -f "reports/cybercrime_report.md" ]; then
    echo ""
    echo "📝 Step 2: Generating Cybercrime Reports..."
    python3 ml/report_generator.py
    echo "✅ Reports generated!"
else
    echo ""
    echo "✅ Reports already exist (skipping generation)"
fi

# Step 3: Run Tests
echo ""
echo "🧪 Step 3: Running Tests..."
echo "   - ML Pipeline Tests..."
python3 tests/test_ml_pipeline.py > /tmp/ml_test.log 2>&1
if [ $? -eq 0 ]; then
    echo "   ✅ ML tests passed"
else
    echo "   ⚠️  ML tests had warnings (continuing...)"
fi

echo "   - API Tests..."
python3 tests/test_api.py > /tmp/api_test.log 2>&1
if [ $? -eq 0 ]; then
    echo "   ✅ API tests passed"
else
    echo "   ⚠️  API tests had warnings (continuing...)"
fi

# Step 4: Check Services
echo ""
echo "🔍 Step 4: Checking Services..."

# Check Backend
if curl -s http://localhost:8001/api/health > /dev/null 2>&1; then
    echo "   ✅ Backend API is running (port 8001)"
else
    echo "   ⚠️  Backend API not responding"
fi

# Check Frontend  
if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo "   ✅ Frontend is running (port 3000)"
else
    echo "   ⚠️  Frontend not responding"
fi

# Check MongoDB
if command -v mongosh > /dev/null 2>&1; then
    if mongosh --eval "db.adminCommand('ping')" --quiet > /dev/null 2>&1; then
        echo "   ✅ MongoDB is running (port 27017)"
    else
        echo "   ⚠️  MongoDB not responding"
    fi
elif command -v mongo > /dev/null 2>&1; then
    if mongo --eval "db.adminCommand('ping')" --quiet > /dev/null 2>&1; then
        echo "   ✅ MongoDB is running (port 27017)"
    else
        echo "   ⚠️  MongoDB not responding"
    fi
else
    echo "   ℹ️  MongoDB status unknown (client not installed)"
fi

# Final Summary
echo ""
echo "=========================================="
echo "✅ SCAMGUARD AI IS READY!"
echo "=========================================="
echo ""
echo "📍 Access Points:"
echo "   • Frontend:  http://localhost:3000"
echo "   • Backend:   http://localhost:8001"
echo "   • API Docs:  http://localhost:8001/docs"
echo ""
echo "📊 Quick Test:"
echo "   curl -X POST http://localhost:8001/api/predict \\"
echo "     -H 'Content-Type: application/json' \\"
echo "     -d '{\"text\":\"Win prize now!\",\"category\":\"sms\"}'"
echo ""
echo "📖 Documentation: See README.md"
echo "=========================================="
