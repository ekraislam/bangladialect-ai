"""
Baseline Experiment Script: Multi-Dialect & Low-Resource Language Classification
Trains a fast, robust baseline using TF-IDF with character & word n-grams and Logistic Regression.
Reports Accuracy, Macro F1-score, and per-dialect metrics on the test split.
"""

import os
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.metrics import classification_report, accuracy_score, f1_score
import joblib

def run_baseline():
    data_path = os.path.join("data", "master_dialect_classification.csv")
    if not os.path.exists(data_path):
        print(f"Error: {data_path} not found. Please run build_dataset.py first.")
        return

    print("=" * 60)
    print("Loading Master Dialect Classification Dataset...")
    print("=" * 60)
    df = pd.read_csv(data_path)
    
    # Filter splits
    train_df = df[df['split'] == 'train'].dropna(subset=['text', 'label'])
    test_df = df[df['split'] == 'test'].dropna(subset=['text', 'label'])
    
    print(f"Train samples: {len(train_df):,}")
    print(f"Test samples:  {len(test_df):,}")
    print(f"Unique classes: {train_df['label'].nunique()} ({list(train_df['label'].unique())})")
    
    X_train, y_train = train_df['text'], train_df['label']
    X_test, y_test = test_df['text'], test_df['label']
    
    print("\nBuilding TF-IDF Feature Pipeline (Word 1-3 grams + Char 2-5 grams)...")
    features = FeatureUnion([
        ('word_tfidf', TfidfVectorizer(ngram_range=(1, 3), max_features=25000, sublinear_tf=True)),
        ('char_tfidf', TfidfVectorizer(ngram_range=(2, 5), analyzer='char', max_features=35000, sublinear_tf=True))
    ])
    
    pipeline = Pipeline([
        ('features', features),
        ('clf', LogisticRegression(max_iter=1000, C=2.0, class_weight='balanced', solver='lbfgs', n_jobs=-1))
    ])
    
    print("Training Baseline Classifier (Logistic Regression)...")
    pipeline.fit(X_train, y_train)
    
    print("Evaluating on Test Set...")
    y_pred = pipeline.predict(X_test)
    
    acc = accuracy_score(y_test, y_pred)
    macro_f1 = f1_score(y_test, y_pred, average='macro')
    weighted_f1 = f1_score(y_test, y_pred, average='weighted')
    
    print("\n" + "=" * 60)
    print("BASELINE PERFORMANCE METRICS")
    print("=" * 60)
    print(f"Test Accuracy:    {acc * 100:.2f}%")
    print(f"Macro F1-Score:   {macro_f1 * 100:.2f}%")
    print(f"Weighted F1-Score:{weighted_f1 * 100:.2f}%")
    
    print("\nDetailed Per-Dialect Classification Report:")
    print(classification_report(y_test, y_pred, digits=4))
    
    # Save model
    models_dir = "models"
    os.makedirs(models_dir, exist_ok=True)
    model_path = os.path.join(models_dir, "baseline_dialect_model.joblib")
    joblib.dump(pipeline, model_path)
    print(f"Trained baseline model saved to: {model_path}")
    
    # Interactive test
    print("\n" + "=" * 60)
    print("Sample Dialect Predictions with Confidence:")
    print("=" * 60)
    test_phrases = [
        "অ্যাঁই ভাত ন হাইয়্যুম অ্যাঁর মনত জ্বালা",   # Chittagonian
        "আরে এক গেলাস হানি দে",                     # Noakhailla
        "আইজকা আমার মনডা ভালা না",                  # Barishali
        "𑄖𑄢𑄴 𑄚𑄪𑄃𑄧 𑄥𑄪𑄣𑄪𑄟𑄴 𑄣𑄉𑄨𑄝𑄇𑄴।",           # Chakma
        "আজকে আবহাওয়া খুব চমৎকার এবং পরিষ্কার।"     # Standard Bangla
    ]
    for phrase in test_phrases:
        pred = pipeline.predict([phrase])[0]
        probs = pipeline.predict_proba([phrase])[0]
        confidence = max(probs) * 100
        print(f"Input:      '{phrase}'")
        print(f"Predicted:  {pred} ({confidence:.1f}% confidence)\n")

if __name__ == '__main__':
    run_baseline()
