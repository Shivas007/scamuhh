from fastapi import FastAPI, APIRouter, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import joblib
import json

ROOT_DIR = Path(__file__).parent
BASE_DIR = ROOT_DIR.parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Load ML model and vectorizer
MODELS_DIR = BASE_DIR / "models"
REPORTS_DIR = BASE_DIR / "reports"

try:
    ml_model = joblib.load(MODELS_DIR / "model.joblib")
    vectorizer = joblib.load(MODELS_DIR / "vectorizer.joblib")
    
    # Load model metadata
    with open(MODELS_DIR / "model_metadata.json") as f:
        model_metadata = json.load(f)
    
    # Load explainability summary
    with open(MODELS_DIR / "explainability_summary.json") as f:
        explainability_data = json.load(f)
    
    model_loaded = True
    logger_msg = "✅ ML model loaded successfully"
except Exception as e:
    model_loaded = False
    ml_model = None
    vectorizer = None
    model_metadata = {}
    explainability_data = {}
    logger_msg = f"⚠️ ML model not loaded: {e}"

# Create the main app without a prefix
app = FastAPI(
    title="Scam Detection API",
    description="AI-Powered Scam Detection and Cybercrime Analysis System",
    version="1.0.0"
)

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# ========== PYDANTIC MODELS ==========

class PredictionRequest(BaseModel):
    text: str = Field(..., description="Text to analyze (SMS, URL, phone, or message)")
    category: Optional[str] = Field("general", description="Category: sms, url, phone, or general")

class PredictionResponse(BaseModel):
    is_scam: bool
    confidence: float
    prediction: str  # "Scam" or "Legit"
    explanation: str
    category: str
    top_indicators: List[dict]

class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    model_accuracy: Optional[float]
    timestamp: str

class ScamLog(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    text: str
    category: str
    is_scam: bool
    confidence: float
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class CybercrimeStatsResponse(BaseModel):
    india: dict
    tamil_nadu: dict
    news_references: List[dict]
    generated_at: str


# ========== API ENDPOINTS ==========

@api_router.get("/", tags=["General"])
async def root():
    """Root endpoint"""
    return {
        "message": "🛡️ Scam Detection API",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "predict": "/api/predict",
            "health": "/api/health",
            "report": "/api/report",
            "stats": "/api/stats"
        }
    }


@api_router.get("/health", response_model=HealthResponse, tags=["General"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy" if model_loaded else "degraded",
        "model_loaded": model_loaded,
        "model_accuracy": model_metadata.get("accuracy") if model_loaded else None,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


@api_router.post("/predict", response_model=PredictionResponse, tags=["Scam Detection"])
async def predict_scam(request: PredictionRequest):
    """
    Predict if input text is a scam
    
    - **text**: Text to analyze (SMS message, URL, phone number, etc.)
    - **category**: Optional category (sms, url, phone, general)
    """
    if not model_loaded:
        raise HTTPException(status_code=503, detail="ML model not loaded. Please train the model first.")
    
    try:
        # Transform text using TF-IDF vectorizer
        text_vectorized = vectorizer.transform([request.text])
        
        # Get prediction and probability
        prediction = ml_model.predict(text_vectorized)[0]
        probabilities = ml_model.predict_proba(text_vectorized)[0]
        
        is_scam = bool(prediction == 1)
        confidence = float(probabilities[1] if is_scam else probabilities[0])
        
        # Get feature importance for this prediction
        feature_names = vectorizer.get_feature_names_out()
        text_features = text_vectorized.toarray()[0]
        
        # Get top contributing features
        feature_contributions = []
        for idx, value in enumerate(text_features):
            if value > 0:
                feature_contributions.append({
                    "feature": feature_names[idx],
                    "score": float(value)
                })
        
        # Sort by score and get top 5
        top_indicators = sorted(feature_contributions, key=lambda x: x['score'], reverse=True)[:5]
        
        # Generate explanation
        if is_scam:
            explanation = f"⚠️ Scam detected with {confidence*100:.1f}% confidence. "
            if top_indicators:
                top_words = [ind['feature'] for ind in top_indicators[:3]]
                explanation += f"Key indicators: {', '.join(top_words)}"
        else:
            explanation = f"✅ Appears legitimate with {confidence*100:.1f}% confidence."
        
        # Log to database
        log_entry = ScamLog(
            text=request.text,
            category=request.category,
            is_scam=is_scam,
            confidence=confidence
        )
        
        log_dict = log_entry.model_dump()
        log_dict['timestamp'] = log_dict['timestamp'].isoformat()
        
        try:
            await db.scam_logs.insert_one(log_dict)
        except Exception as e:
            logger.warning(f"Failed to log prediction: {e}")
        
        return {
            "is_scam": is_scam,
            "confidence": confidence,
            "prediction": "Scam" if is_scam else "Legit",
            "explanation": explanation,
            "category": request.category,
            "top_indicators": top_indicators
        }
        
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@api_router.get("/stats", response_model=CybercrimeStatsResponse, tags=["Cybercrime Reports"])
async def get_cybercrime_stats():
    """Get India and Tamil Nadu cybercrime statistics"""
    try:
        stats_file = REPORTS_DIR / "cybercrime_stats.json"
        
        if not stats_file.exists():
            raise HTTPException(status_code=404, detail="Statistics not generated yet. Please run report generator.")
        
        with open(stats_file) as f:
            stats = json.load(f)
        
        return stats
        
    except Exception as e:
        logger.error(f"Error loading stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/report/markdown", tags=["Cybercrime Reports"])
async def get_report_markdown():
    """Get cybercrime report in Markdown format"""
    report_file = REPORTS_DIR / "cybercrime_report.md"
    
    if not report_file.exists():
        raise HTTPException(status_code=404, detail="Report not generated yet")
    
    with open(report_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    return {"content": content, "format": "markdown"}


@api_router.get("/report/pdf", tags=["Cybercrime Reports"])
async def get_report_pdf():
    """Download cybercrime report as PDF"""
    report_file = REPORTS_DIR / "cybercrime_report.pdf"
    
    if not report_file.exists():
        raise HTTPException(status_code=404, detail="PDF report not generated yet")
    
    return FileResponse(
        report_file,
        media_type="application/pdf",
        filename="cybercrime_report_india_tn.pdf"
    )


@api_router.get("/logs", tags=["Analytics"])
async def get_prediction_logs(limit: int = 100):
    """Get recent prediction logs"""
    try:
        logs = await db.scam_logs.find({}, {"_id": 0}).sort("timestamp", -1).limit(limit).to_list(limit)
        
        # Convert ISO strings back to datetime for response
        for log in logs:
            if isinstance(log.get('timestamp'), str):
                log['timestamp'] = datetime.fromisoformat(log['timestamp'])
        
        return {"logs": logs, "count": len(logs)}
        
    except Exception as e:
        logger.error(f"Error fetching logs: {e}")
        return {"logs": [], "count": 0, "error": str(e)}


@api_router.get("/analytics", tags=["Analytics"])
async def get_analytics():
    """Get analytics dashboard data"""
    try:
        logs = await db.scam_logs.find({}, {"_id": 0}).to_list(1000)
        
        total = len(logs)
        scam_count = sum(1 for log in logs if log.get('is_scam'))
        legit_count = total - scam_count
        
        avg_confidence = sum(log.get('confidence', 0) for log in logs) / total if total > 0 else 0
        
        # Category breakdown
        categories = {}
        for log in logs:
            cat = log.get('category', 'general')
            categories[cat] = categories.get(cat, 0) + 1
        
        return {
            "total_predictions": total,
            "scam_detected": scam_count,
            "legit_detected": legit_count,
            "scam_percentage": (scam_count / total * 100) if total > 0 else 0,
            "avg_confidence": avg_confidence,
            "categories": categories
        }
        
    except Exception as e:
        logger.error(f"Analytics error: {e}")
        return {
            "total_predictions": 0,
            "scam_detected": 0,
            "legit_detected": 0,
            "scam_percentage": 0,
            "avg_confidence": 0,
            "categories": {}
        }


# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Log model status on startup
logger.info(logger_msg)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()