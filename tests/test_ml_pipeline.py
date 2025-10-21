"""
Unit tests for Scam Detection ML Pipeline
"""

import pytest
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from ml.pipeline import generate_synthetic_data, train_model
import pandas as pd
import joblib


def test_generate_synthetic_data():
    """Test synthetic data generation"""
    df = generate_synthetic_data(n_samples=100)
    
    assert len(df) == 100, "Should generate correct number of samples"
    assert 'text' in df.columns, "Should have 'text' column"
    assert 'category' in df.columns, "Should have 'category' column"
    assert 'is_scam' in df.columns, "Should have 'is_scam' column"
    
    # Check balance
    scam_count = df['is_scam'].sum()
    assert 40 <= scam_count <= 60, "Should have roughly balanced classes"
    
    # Check categories
    categories = df['category'].unique()
    assert len(categories) > 0, "Should have at least one category"
    
    print("✅ test_generate_synthetic_data passed")


def test_train_model():
    """Test model training"""
    # Generate small dataset
    df = generate_synthetic_data(n_samples=200)
    
    # Train model
    model, vectorizer, accuracy = train_model(df)
    
    assert model is not None, "Model should be trained"
    assert vectorizer is not None, "Vectorizer should be created"
    assert 0 <= accuracy <= 1, "Accuracy should be between 0 and 1"
    assert accuracy > 0.7, "Model should have decent accuracy (>70%)"
    
    print(f"✅ test_train_model passed (accuracy: {accuracy*100:.2f}%)")


def test_model_prediction():
    """Test model predictions"""
    models_dir = Path(__file__).parent.parent / "models"
    
    # Load model
    model = joblib.load(models_dir / "model.joblib")
    vectorizer = joblib.load(models_dir / "vectorizer.joblib")
    
    # Test scam detection
    scam_text = "Congratulations! You won $1000000. Click here to claim now!"
    scam_vectorized = vectorizer.transform([scam_text])
    scam_pred = model.predict(scam_vectorized)[0]
    
    assert scam_pred == 1, "Should detect obvious scam"
    
    # Test legitimate detection
    legit_text = "Meeting scheduled for tomorrow at 3pm. Please confirm."
    legit_vectorized = vectorizer.transform([legit_text])
    legit_pred = model.predict(legit_vectorized)[0]
    
    assert legit_pred == 0, "Should detect legitimate message"
    
    print("✅ test_model_prediction passed")


def test_model_files_exist():
    """Test that model files were created"""
    models_dir = Path(__file__).parent.parent / "models"
    
    assert (models_dir / "model.joblib").exists(), "Model file should exist"
    assert (models_dir / "vectorizer.joblib").exists(), "Vectorizer file should exist"
    assert (models_dir / "model_metadata.json").exists(), "Metadata file should exist"
    assert (models_dir / "feature_importance.json").exists(), "Feature importance file should exist"
    
    print("✅ test_model_files_exist passed")


if __name__ == "__main__":
    print("="*60)
    print("🧪 RUNNING ML PIPELINE TESTS")
    print("="*60)
    
    test_generate_synthetic_data()
    test_model_files_exist()
    test_model_prediction()
    
    print("\n" + "="*60)
    print("✅ ALL TESTS PASSED!")
    print("="*60)
