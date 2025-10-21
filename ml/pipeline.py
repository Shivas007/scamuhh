"""
ML Pipeline for Scam Detection
Trains a lightweight RandomForest classifier optimized for free-tier resources
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import joblib
import json
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Paths
BASE_DIR = Path(__file__).parent.parent
MODELS_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"

# Ensure directories exist
MODELS_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)
REPORTS_DIR.mkdir(exist_ok=True)


def generate_synthetic_data(n_samples=2000):
    """Generate synthetic scam detection training data"""
    print(f"📊 Generating {n_samples} synthetic training samples...")
    
    # Scam patterns
    scam_keywords = [
        "congratulations you won", "claim your prize", "urgent action required",
        "verify your account", "suspended account", "click here immediately",
        "lottery winner", "tax refund pending", "confirm your identity",
        "free gift card", "limited time offer", "act now", "call immediately",
        "bank account locked", "unusual activity detected", "reset password now",
        "win iPhone", "claim reward", "you have been selected", "inheritance money",
        "send money urgently", "transfer funds", "government grant approved",
        "loan approved instantly", "easy money", "work from home earn lakhs",
        "bitcoin investment guaranteed", "double your money", "risk-free returns"
    ]
    
    # Legitimate patterns
    legit_keywords = [
        "meeting scheduled for tomorrow", "project deadline reminder",
        "invoice attached for review", "thank you for your order",
        "appointment confirmation", "delivery scheduled", "receipt from purchase",
        "subscription renewal notice", "welcome to our service",
        "password changed successfully", "login from new device",
        "monthly statement available", "update your preferences",
        "team meeting at 3pm", "please review the document",
        "your order has shipped", "feedback requested", "event invitation",
        "newsletter subscription confirmed", "profile updated successfully"
    ]
    
    # Scam URLs
    scam_urls = [
        "http://paypa1.com/verify", "https://amaz0n-security.net/login",
        "http://bank-verify.xyz/account", "https://win-prize.click/claim",
        "http://gov-refund.info/tax", "https://secure-login-bank.ru/verify",
        "http://apple-id-locked.net/unlock", "https://your-bank-alert.tk/confirm",
        "http://lottery-winner-2024.ml/claim", "https://urgent-action-required.ga/verify"
    ]
    
    # Legit URLs
    legit_urls = [
        "https://www.google.com", "https://www.amazon.com/orders",
        "https://www.linkedin.com/jobs", "https://github.com/notifications",
        "https://mail.google.com", "https://www.wikipedia.org",
        "https://stackoverflow.com/questions", "https://www.microsoft.com/support",
        "https://www.netflix.com/browse", "https://www.youtube.com/watch"
    ]
    
    # Scam phone patterns
    scam_phones = [
        "+1-900-", "+44-900-", "+91-1900-", "1-800-SCAM-", 
        "+1-876-", "+234-", "+91-9999999", "0000000000"
    ]
    
    # Legit phone patterns  
    legit_phones = [
        "+91-98", "+1-415-", "+44-20-", "+91-80-",
        "+1-650-", "+91-11-", "+44-161-", "+1-212-"
    ]
    
    data = []
    
    # Generate scam samples (50% of dataset)
    for i in range(n_samples // 2):
        if i % 3 == 0:  # URL scam
            url = np.random.choice(scam_urls)
            text = f"Visit {url} {np.random.choice(scam_keywords)}"
            category = "url"
        elif i % 3 == 1:  # SMS scam
            text = np.random.choice(scam_keywords) + " " + np.random.choice(scam_keywords)
            category = "sms"
        else:  # Phone scam
            phone = np.random.choice(scam_phones) + str(np.random.randint(100000, 999999))
            text = f"Call {phone} {np.random.choice(scam_keywords)}"
            category = "phone"
        
        data.append({
            "text": text,
            "category": category,
            "is_scam": 1
        })
    
    # Generate legitimate samples (50% of dataset)
    for i in range(n_samples // 2):
        if i % 3 == 0:  # URL legit
            url = np.random.choice(legit_urls)
            text = f"Check out {url} {np.random.choice(legit_keywords)}"
            category = "url"
        elif i % 3 == 1:  # SMS legit
            text = np.random.choice(legit_keywords)
            category = "sms"
        else:  # Phone legit
            phone = np.random.choice(legit_phones) + str(np.random.randint(100000, 999999))
            text = f"Contact {phone} {np.random.choice(legit_keywords)}"
            category = "phone"
        
        data.append({
            "text": text,
            "category": category,
            "is_scam": 0
        })
    
    df = pd.DataFrame(data)
    
    # Shuffle the dataset
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Save dataset
    dataset_path = DATA_DIR / "scam_dataset.csv"
    df.to_csv(dataset_path, index=False)
    print(f"✅ Dataset saved to {dataset_path}")
    print(f"   - Total samples: {len(df)}")
    print(f"   - Scam samples: {df['is_scam'].sum()}")
    print(f"   - Legit samples: {len(df) - df['is_scam'].sum()}")
    
    return df


def train_model(df):
    """Train RandomForest classifier with TF-IDF features"""
    print("\n🤖 Training RandomForest model...")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        df['text'], df['is_scam'], 
        test_size=0.2, 
        random_state=42,
        stratify=df['is_scam']
    )
    
    print(f"   - Training samples: {len(X_train)}")
    print(f"   - Test samples: {len(X_test)}")
    
    # TF-IDF Vectorization (lightweight - max 500 features)
    print("   - Creating TF-IDF features...")
    vectorizer = TfidfVectorizer(
        max_features=500,  # Keep it lightweight
        ngram_range=(1, 2),
        min_df=2
    )
    X_train_tfidf = vectorizer.fit_transform(X_train)
    X_test_tfidf = vectorizer.transform(X_test)
    
    # Train RandomForest (optimized for low resources)
    print("   - Training RandomForest classifier...")
    clf = RandomForestClassifier(
        n_estimators=50,  # Fewer trees for speed
        max_depth=10,     # Limit depth
        min_samples_split=10,
        min_samples_leaf=5,
        random_state=42,
        n_jobs=-1,        # Use all available cores
        verbose=0
    )
    
    clf.fit(X_train_tfidf, y_train)
    
    # Evaluate
    print("   - Evaluating model...")
    y_pred = clf.predict(X_test_tfidf)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"\n✅ Model Training Complete!")
    print(f"   - Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
    
    # Detailed metrics
    print("\n📊 Classification Report:")
    print(classification_report(y_test, y_pred, target_names=['Legit', 'Scam']))
    
    # Confusion Matrix
    cm = confusion_matrix(y_test, y_pred)
    print(f"\n📈 Confusion Matrix:")
    print(f"   [[TN={cm[0,0]}, FP={cm[0,1]}],")
    print(f"    [FN={cm[1,0]}, TP={cm[1,1]}]]")
    
    # Save model and vectorizer
    model_path = MODELS_DIR / "model.joblib"
    vectorizer_path = MODELS_DIR / "vectorizer.joblib"
    
    print(f"\n💾 Saving model...")
    joblib.dump(clf, model_path, compress=3)  # Compression level 3
    joblib.dump(vectorizer, vectorizer_path, compress=3)
    
    print(f"   - Model saved: {model_path}")
    print(f"   - Vectorizer saved: {vectorizer_path}")
    
    # Save feature importance
    feature_names = vectorizer.get_feature_names_out()
    feature_importance = pd.DataFrame({
        'feature': feature_names,
        'importance': clf.feature_importances_
    }).sort_values('importance', ascending=False).head(20)
    
    feature_importance_path = MODELS_DIR / "feature_importance.json"
    feature_importance.to_json(feature_importance_path, orient='records', indent=2)
    print(f"   - Feature importance saved: {feature_importance_path}")
    
    # Save model metadata
    metadata = {
        "model_type": "RandomForestClassifier",
        "accuracy": float(accuracy),
        "n_samples_train": len(X_train),
        "n_samples_test": len(X_test),
        "n_features": X_train_tfidf.shape[1],
        "n_estimators": 50,
        "max_depth": 10,
        "training_date": pd.Timestamp.now().isoformat()
    }
    
    metadata_path = MODELS_DIR / "model_metadata.json"
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    print(f"   - Metadata saved: {metadata_path}")
    
    return clf, vectorizer, accuracy


def generate_explainability_summary():
    """Generate SHAP-like explainability summary"""
    print("\n🔍 Generating explainability summary...")
    
    # Load feature importance
    feature_importance_path = MODELS_DIR / "feature_importance.json"
    if not feature_importance_path.exists():
        print("   ⚠️  Feature importance file not found")
        return
    
    with open(feature_importance_path) as f:
        features = json.load(f)
    
    # Create summary
    summary = {
        "explanation": "Top features influencing scam detection",
        "top_scam_indicators": [
            {"feature": f['feature'], "importance": f['importance']} 
            for f in features[:10]
        ],
        "interpretation": {
            "how_it_works": "The model analyzes text patterns, keywords, and URL structures to identify scams",
            "key_signals": [
                "Urgent action requests (e.g., 'act now', 'immediately')",
                "Prize/lottery mentions",
                "Suspicious domain patterns",
                "Money transfer requests",
                "Account verification requests"
            ]
        }
    }
    
    explainability_path = MODELS_DIR / "explainability_summary.json"
    with open(explainability_path, 'w') as f:
        json.dump(summary, f, indent=2)
    
    print(f"   ✅ Explainability summary saved: {explainability_path}")
    print(f"\n🎯 Top 5 Scam Indicators:")
    for i, feat in enumerate(features[:5], 1):
        print(f"      {i}. '{feat['feature']}' (importance: {feat['importance']:.4f})")


def main():
    """Main pipeline execution"""
    print("="*60)
    print("🚀 SCAM DETECTION ML PIPELINE")
    print("="*60)
    
    # Step 1: Generate synthetic data
    df = generate_synthetic_data(n_samples=2000)
    
    # Step 2: Train model
    clf, vectorizer, accuracy = train_model(df)
    
    # Step 3: Generate explainability
    generate_explainability_summary()
    
    print("\n" + "="*60)
    print("✅ PIPELINE COMPLETE!")
    print("="*60)
    print(f"📁 Model location: {MODELS_DIR / 'model.joblib'}")
    print(f"📊 Model accuracy: {accuracy*100:.2f}%")
    print(f"💡 Ready for predictions via /api/predict endpoint")
    print("="*60)


if __name__ == "__main__":
    main()
