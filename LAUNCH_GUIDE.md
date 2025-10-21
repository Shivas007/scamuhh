# 🚀 Quick Launch Guide - ScamGuard AI

## For Users Who Want to Get Started FAST

---

## Option 1: Docker (Recommended) - 2 Commands

```bash
# 1. Start everything
docker-compose up --build

# 2. Open browser
# Frontend: http://localhost:3000
# API Docs: http://localhost:8001/docs
```

**That's it!** Everything runs automatically:
- ✅ ML model trains on first start
- ✅ Reports generate automatically
- ✅ Backend API starts
- ✅ Frontend launches
- ✅ MongoDB initializes

---

## Option 2: Local Development - Step by Step

### Prerequisites
```bash
# Check if you have these installed:
python --version  # Need 3.11+
node --version    # Need 18+
yarn --version    # Need 1.22+
mongod --version  # Need 7.0+
```

### Launch Steps

```bash
# 1. Train ML Model (30 seconds)
python ml/pipeline.py

# 2. Generate Reports (10 seconds)
python ml/report_generator.py

# 3. Start MongoDB (in terminal 1)
mongod --dbpath ./data/db

# 4. Start Backend (in terminal 2)
cd backend
uvicorn server:app --port 8001 --reload

# 5. Start Frontend (in terminal 3)
cd frontend
yarn start

# 6. Open Browser
# http://localhost:3000
```

---

## Option 3: Use the Launch Script

```bash
# One command to verify everything
bash launch.sh

# Then access:
# http://localhost:3000
```

---

## 🧪 Quick Tests

### Test 1: Check Backend Health
```bash
curl http://localhost:8001/api/health
# Expected: {"status":"healthy","model_loaded":true}
```

### Test 2: Detect a Scam
```bash
curl -X POST http://localhost:8001/api/predict \
  -H "Content-Type: application/json" \
  -d '{"text":"Congratulations! You won $1000000","category":"sms"}'
# Expected: {"is_scam":true,"confidence":0.77...}
```

### Test 3: Get Cybercrime Stats
```bash
curl http://localhost:8001/api/stats
# Expected: India and Tamil Nadu statistics
```

---

## 🎯 What to Do After Launch

### 1. Try the Scam Detector
- Go to http://localhost:3000
- Select category (SMS/URL/Phone/General)
- Enter suspicious content
- Click "🔍 Detect Scam"
- See real-time AI prediction!

### 2. View Analytics
- Click "Analytics" in navigation
- See detection statistics
- View charts and graphs
- Check recent logs

### 3. Explore Cybercrime Reports
- Click "Reports" in navigation
- See India & Tamil Nadu data
- Interactive charts
- Download PDF report

---

## 🐛 Troubleshooting

### Backend not starting?
```bash
# Check if model exists
ls -la models/model.joblib

# Retrain if needed
python ml/pipeline.py

# Check logs
tail -f /var/log/supervisor/backend.err.log
```

### Frontend showing errors?
```bash
# Check backend is running
curl http://localhost:8001/api/health

# Verify environment variable
cat frontend/.env
# Should have: REACT_APP_BACKEND_URL=http://localhost:8001
```

### MongoDB connection failed?
```bash
# Start MongoDB
docker-compose up mongodb
# OR
mongod --dbpath ./data/db
```

### Port already in use?
```bash
# Check what's using port 8001
lsof -i :8001

# Check what's using port 3000
lsof -i :3000

# Kill process if needed
kill -9 <PID>
```

---

## 📊 System Requirements

### Minimum (Free Tier)
- **CPU**: 1 vCPU
- **RAM**: 1.5GB
- **Storage**: 1GB
- **GPU**: NOT required ✅

### Recommended
- **CPU**: 2 vCPU
- **RAM**: 2GB
- **Storage**: 2GB

---

## 🎨 Features to Try

1. **Dark Mode Toggle** 🌙
   - Click moon/sun icon in top-right
   - Follows system preference by default

2. **Multi-Category Detection** 🔍
   - SMS: "You won a lottery!"
   - URL: "http://paypa1.com/verify"
   - Phone: "+91-1900-123456"
   - General: Any suspicious text

3. **Real-time Analytics** 📊
   - See scam detection rate
   - View category breakdown
   - Track confidence scores

4. **India/TN Reports** 📈
   - National cybercrime trends
   - State-specific data
   - City-wise breakdown
   - Scam type distributions

---

## 🚀 Deployment to Cloud

### Deploy to Render.com
1. Push code to GitHub
2. Create new Web Service on Render
3. Select Dockerfile
4. Set environment: `MONGO_URL`
5. Deploy! (Free tier available)

### Deploy to Railway
```bash
railway up
```

### Deploy to Fly.io
```bash
fly launch
fly deploy
```

---

## 📞 Need Help?

- **Documentation**: See README.md
- **API Docs**: http://localhost:8001/docs
- **Test Scripts**: Run `bash launch.sh`

---

## ✅ Success Indicators

You know it's working when:
- ✅ Frontend loads at http://localhost:3000
- ✅ Health check returns `{"status":"healthy"}`
- ✅ Predictions work with confidence scores
- ✅ Charts display in Analytics page
- ✅ Reports page shows India/TN data

---

## 🎉 You're All Set!

**Open http://localhost:3000 and start detecting scams!**

---

**Emergency Cybercrime Helpline: 1930**  
**Report Online: cybercrime.gov.in**

🛡️ **Stay Safe Online!**
