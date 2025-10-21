"""
API endpoint tests
"""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from fastapi.testclient import TestClient
from server import app

client = TestClient(app)


def test_root_endpoint():
    """Test root API endpoint"""
    response = client.get("/api/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data
    print("✅ test_root_endpoint passed")


def test_health_endpoint():
    """Test health check endpoint"""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "model_loaded" in data
    assert data["model_loaded"] == True, "Model should be loaded"
    assert data["status"] == "healthy"
    print("✅ test_health_endpoint passed")


def test_predict_scam():
    """Test scam prediction endpoint"""
    payload = {
        "text": "Congratulations! You won $1000000. Click here immediately!",
        "category": "sms"
    }
    
    response = client.post("/api/predict", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert "is_scam" in data
    assert "confidence" in data
    assert "prediction" in data
    assert "explanation" in data
    
    # Should detect as scam
    assert data["is_scam"] == True, "Should detect obvious scam"
    assert data["confidence"] > 0.5, "Confidence should be reasonable"
    
    print("✅ test_predict_scam passed")


def test_predict_legit():
    """Test legitimate content prediction"""
    payload = {
        "text": "Meeting scheduled for tomorrow at 3pm. Please review the documents.",
        "category": "sms"
    }
    
    response = client.post("/api/predict", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["is_scam"] == False, "Should detect legitimate message"
    assert data["prediction"] == "Legit"
    
    print("✅ test_predict_legit passed")


def test_stats_endpoint():
    """Test cybercrime stats endpoint"""
    response = client.get("/api/stats")
    assert response.status_code == 200
    
    data = response.json()
    assert "india" in data
    assert "tamil_nadu" in data
    assert "news_references" in data
    
    # Check India stats structure
    india = data["india"]
    assert "total_cases" in india
    assert "financial_fraud" in india
    assert india["total_cases"] > 0
    
    print("✅ test_stats_endpoint passed")


def test_analytics_endpoint():
    """Test analytics endpoint"""
    response = client.get("/api/analytics")
    assert response.status_code == 200
    
    data = response.json()
    assert "total_predictions" in data
    assert "scam_detected" in data
    assert "legit_detected" in data
    assert "avg_confidence" in data
    
    print("✅ test_analytics_endpoint passed")


def test_report_markdown_endpoint():
    """Test markdown report endpoint"""
    response = client.get("/api/report/markdown")
    assert response.status_code == 200
    
    data = response.json()
    assert "content" in data
    assert "format" in data
    assert data["format"] == "markdown"
    assert len(data["content"]) > 100, "Report should have substantial content"
    
    print("✅ test_report_markdown_endpoint passed")


def test_invalid_prediction():
    """Test prediction with empty text"""
    payload = {
        "text": "",
        "category": "general"
    }
    
    response = client.post("/api/predict", json=payload)
    # Should still process but might have lower confidence
    assert response.status_code in [200, 422], "Should handle empty text gracefully"
    
    print("✅ test_invalid_prediction passed")


if __name__ == "__main__":
    print("="*60)
    print("🧪 RUNNING API TESTS")
    print("="*60)
    
    test_root_endpoint()
    test_health_endpoint()
    test_predict_scam()
    test_predict_legit()
    test_stats_endpoint()
    test_analytics_endpoint()
    test_report_markdown_endpoint()
    test_invalid_prediction()
    
    print("\n" + "="*60)
    print("✅ ALL API TESTS PASSED!")
    print("="*60)
