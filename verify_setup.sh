#!/bin/bash

# Complete Setup Verification Script

echo "=========================================="
echo "🔍 SCAMGUARD AI - SETUP VERIFICATION"
echo "=========================================="
echo ""

PASS=0
FAIL=0

# Check files
echo "📁 Checking Files..."

check_file() {
    if [ -f "$1" ]; then
        echo "  ✅ $1"
        ((PASS++))
    else
        echo "  ❌ $1 - MISSING"
        ((FAIL++))
    fi
}

check_file "ml/pipeline.py"
check_file "ml/report_generator.py"
check_file "backend/server.py"
check_file "backend/requirements.txt"
check_file "frontend/src/App.js"
check_file "Dockerfile"
check_file "docker-compose.yml"
check_file "README.md"
check_file "LAUNCH_GUIDE.md"
check_file "PROJECT_SUMMARY.md"
check_file "launch.sh"
check_file "tests/test_ml_pipeline.py"
check_file "tests/test_api.py"

echo ""
echo "🤖 Checking ML Artifacts..."

check_file "models/model.joblib"
check_file "models/vectorizer.joblib"
check_file "models/model_metadata.json"
check_file "reports/cybercrime_report.md"
check_file "reports/cybercrime_report.pdf"
check_file "data/scam_dataset.csv"

echo ""
echo "🌐 Checking Services..."

# Backend
if curl -s http://localhost:8001/api/health | grep -q "healthy"; then
    echo "  ✅ Backend API (port 8001)"
    ((PASS++))
else
    echo "  ❌ Backend API - Not responding"
    ((FAIL++))
fi

# Frontend
if curl -s http://localhost:3000 | grep -q "ScamGuard"; then
    echo "  ✅ Frontend (port 3000)"
    ((PASS++))
else
    echo "  ❌ Frontend - Not responding"
    ((FAIL++))
fi

# MongoDB
if mongosh --eval "db.adminCommand('ping')" --quiet > /dev/null 2>&1; then
    echo "  ✅ MongoDB (port 27017)"
    ((PASS++))
elif mongo --eval "db.adminCommand('ping')" --quiet > /dev/null 2>&1; then
    echo "  ✅ MongoDB (port 27017)"
    ((PASS++))
else
    echo "  ℹ️  MongoDB - Cannot verify (client not found)"
fi

echo ""
echo "🧪 Running Quick API Tests..."

# Test prediction endpoint
PREDICTION=$(curl -s -X POST http://localhost:8001/api/predict \
  -H "Content-Type: application/json" \
  -d '{"text":"Win prize now","category":"sms"}')

if echo "$PREDICTION" | grep -q "is_scam"; then
    echo "  ✅ Prediction endpoint working"
    ((PASS++))
else
    echo "  ❌ Prediction endpoint failed"
    ((FAIL++))
fi

# Test stats endpoint
if curl -s http://localhost:8001/api/stats | grep -q "tamil_nadu"; then
    echo "  ✅ Stats endpoint working"
    ((PASS++))
else
    echo "  ❌ Stats endpoint failed"
    ((FAIL++))
fi

# Test analytics endpoint
if curl -s http://localhost:8001/api/analytics | grep -q "total_predictions"; then
    echo "  ✅ Analytics endpoint working"
    ((PASS++))
else
    echo "  ❌ Analytics endpoint failed"
    ((FAIL++))
fi

echo ""
echo "=========================================="
echo "📊 VERIFICATION SUMMARY"
echo "=========================================="
echo "✅ Passed: $PASS"
echo "❌ Failed: $FAIL"
echo ""

if [ $FAIL -eq 0 ]; then
    echo "🎉 ALL CHECKS PASSED!"
    echo "✅ System is fully operational!"
    echo ""
    echo "🚀 Access your app:"
    echo "   Frontend: http://localhost:3000"
    echo "   Backend:  http://localhost:8001"
    echo "   API Docs: http://localhost:8001/docs"
    echo ""
    exit 0
else
    echo "⚠️  Some checks failed. Please review:"
    echo "   - Run: bash launch.sh"
    echo "   - Check logs: tail -f /var/log/supervisor/*.log"
    echo ""
    exit 1
fi
