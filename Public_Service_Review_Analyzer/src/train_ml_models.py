"""
Training TF-IDF + ML Classifiers untuk sentiment analysis
Baseline models: Logistic Regression, SVM, Random Forest
"""
import pandas as pd
import numpy as np
from pathlib import Path
import pickle
import json
from datetime import datetime

from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import (
    classification_report, 
    confusion_matrix, 
    accuracy_score,
    f1_score,
    precision_score,
    recall_score
)

import matplotlib.pyplot as plt
import seaborn as sns

from preprocess import preprocess_text, preprocess_dataframe

# Paths
DATA_DIR = Path(__file__).parent.parent / "data"
MODEL_DIR = Path(__file__).parent.parent / "models"
EVAL_DIR = Path(__file__).parent.parent / "evaluation"
MODEL_DIR.mkdir(exist_ok=True)
EVAL_DIR.mkdir(exist_ok=True)


def load_and_prepare_data(data_path):
    """
    Load dan prepare dataset
    """
    print(f"Loading data from {data_path}...")
    df = pd.read_csv(data_path)
    
    print(f"Original dataset: {len(df)} rows")
    print(f"Sentiment distribution:\n{df['sentimen'].value_counts()}")
    
    # Filter hanya positif dan negatif (remove netral untuk binary classification)
    # Atau bisa keep semua untuk multi-class
    print("\nFiltering for binary classification (positif vs negatif)...")
    df = df[df['sentimen'].isin(['positif', 'negatif'])].copy()
    
    print(f"Filtered dataset: {len(df)} rows")
    print(f"Class distribution:\n{df['sentimen'].value_counts()}")
    
    # Preprocessing
    print("\nPreprocessing text...")
    df = preprocess_dataframe(
        df, 
        text_column='ulasan',
        output_column='text_cleaned',
        lowercase=True,
        remove_url=True,
        remove_mention=True,
        remove_emoji=True,
        remove_number=True,
        normalize_slang_words=True,
        remove_punct=True,
        remove_stopwords=False,  # Keep for sentiment
        apply_stemming=True      # Apply stemming untuk feature extraction
    )
    
    # Remove empty texts
    df = df[df['text_cleaned'].str.strip() != ''].copy()
    print(f"After removing empty texts: {len(df)} rows")
    
    return df


def create_tfidf_features(X_train, X_test, max_features=5000, ngram_range=(1, 2)):
    """
    Create TF-IDF features
    """
    print(f"\nCreating TF-IDF features...")
    print(f"Max features: {max_features}, N-gram range: {ngram_range}")
    
    vectorizer = TfidfVectorizer(
        max_features=max_features,
        ngram_range=ngram_range,
        min_df=2,
        max_df=0.95,
        sublinear_tf=True
    )
    
    X_train_tfidf = vectorizer.fit_transform(X_train)
    X_test_tfidf = vectorizer.transform(X_test)
    
    print(f"TF-IDF shape - Train: {X_train_tfidf.shape}, Test: {X_test_tfidf.shape}")
    
    return vectorizer, X_train_tfidf, X_test_tfidf


def train_logistic_regression(X_train, y_train, use_grid_search=True):
    """
    Train Logistic Regression with optional hyperparameter tuning
    """
    print("\n" + "="*60)
    print("Training Logistic Regression...")
    print("="*60)
    
    if use_grid_search:
        print("Performing Grid Search for hyperparameter tuning...")
        param_grid = {
            'C': [0.1, 1.0, 10.0],
            'penalty': ['l2'],
            'solver': ['lbfgs', 'liblinear'],
            'max_iter': [200]
        }
        
        lr = LogisticRegression(random_state=42, class_weight='balanced')
        grid_search = GridSearchCV(
            lr, param_grid, cv=5, scoring='f1_macro', 
            n_jobs=-1, verbose=1
        )
        grid_search.fit(X_train, y_train)
        
        print(f"Best parameters: {grid_search.best_params_}")
        print(f"Best CV F1-score: {grid_search.best_score_:.4f}")
        
        return grid_search.best_estimator_, grid_search.best_params_
    else:
        lr = LogisticRegression(
            C=1.0, 
            random_state=42, 
            class_weight='balanced',
            max_iter=200
        )
        lr.fit(X_train, y_train)
        return lr, {}


def train_svm(X_train, y_train, use_grid_search=False):
    """
    Train SVM (Linear SVC for speed)
    """
    print("\n" + "="*60)
    print("Training Support Vector Machine (Linear SVC)...")
    print("="*60)
    
    if use_grid_search:
        print("Performing Grid Search... (This may take a while)")
        param_grid = {
            'C': [0.1, 1.0, 10.0],
            'kernel': ['linear'],
            'gamma': ['scale']
        }
        
        svm = SVC(random_state=42, class_weight='balanced')
        grid_search = GridSearchCV(
            svm, param_grid, cv=3, scoring='f1_macro',
            n_jobs=-1, verbose=1
        )
        grid_search.fit(X_train, y_train)
        
        print(f"Best parameters: {grid_search.best_params_}")
        print(f"Best CV F1-score: {grid_search.best_score_:.4f}")
        
        return grid_search.best_estimator_, grid_search.best_params_
    else:
        # Use Linear SVC for faster training
        from sklearn.svm import LinearSVC
        svm = LinearSVC(
            C=1.0,
            random_state=42,
            class_weight='balanced',
            max_iter=1000
        )
        svm.fit(X_train, y_train)
        return svm, {}


def train_random_forest(X_train, y_train, use_grid_search=False):
    """
    Train Random Forest
    """
    print("\n" + "="*60)
    print("Training Random Forest...")
    print("="*60)
    
    if use_grid_search:
        print("Performing Grid Search...")
        param_grid = {
            'n_estimators': [100, 200],
            'max_depth': [10, 20, None],
            'min_samples_split': [2, 5],
            'min_samples_leaf': [1, 2]
        }
        
        rf = RandomForestClassifier(random_state=42, class_weight='balanced')
        grid_search = GridSearchCV(
            rf, param_grid, cv=3, scoring='f1_macro',
            n_jobs=-1, verbose=1
        )
        grid_search.fit(X_train, y_train)
        
        print(f"Best parameters: {grid_search.best_params_}")
        print(f"Best CV F1-score: {grid_search.best_score_:.4f}")
        
        return grid_search.best_estimator_, grid_search.best_params_
    else:
        rf = RandomForestClassifier(
            n_estimators=100,
            max_depth=20,
            random_state=42,
            class_weight='balanced',
            n_jobs=-1
        )
        rf.fit(X_train, y_train)
        return rf, {}


def train_naive_bayes(X_train, y_train):
    """
    Train Multinomial Naive Bayes
    """
    print("\n" + "="*60)
    print("Training Naive Bayes...")
    print("="*60)
    
    nb = MultinomialNB(alpha=1.0)
    nb.fit(X_train, y_train)
    return nb, {}


def evaluate_model(model, X_test, y_test, model_name="Model"):
    """
    Evaluate model and return metrics
    """
    print(f"\n{'='*60}")
    print(f"Evaluating {model_name}")
    print(f"{'='*60}")
    
    y_pred = model.predict(X_test)
    
    # Calculate metrics
    accuracy = accuracy_score(y_test, y_pred)
    precision_macro = precision_score(y_test, y_pred, average='macro', zero_division=0)
    recall_macro = recall_score(y_test, y_pred, average='macro', zero_division=0)
    f1_macro = f1_score(y_test, y_pred, average='macro', zero_division=0)
    
    print(f"Accuracy: {accuracy:.4f}")
    print(f"Macro Precision: {precision_macro:.4f}")
    print(f"Macro Recall: {recall_macro:.4f}")
    print(f"Macro F1-Score: {f1_macro:.4f}")
    
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, zero_division=0))
    
    # Confusion Matrix
    cm = confusion_matrix(y_test, y_pred)
    
    metrics = {
        'model_name': model_name,
        'accuracy': float(accuracy),
        'precision_macro': float(precision_macro),
        'recall_macro': float(recall_macro),
        'f1_macro': float(f1_macro),
        'confusion_matrix': cm.tolist(),
        'classification_report': classification_report(y_test, y_pred, output_dict=True, zero_division=0)
    }
    
    return metrics, y_pred, cm


def plot_confusion_matrix(cm, class_names, model_name, save_path):
    """
    Plot and save confusion matrix
    """
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                xticklabels=class_names, yticklabels=class_names)
    plt.title(f'Confusion Matrix - {model_name}')
    plt.ylabel('True Label')
    plt.xlabel('Predicted Label')
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Confusion matrix saved to {save_path}")
    plt.close()


def save_model_and_vectorizer(model, vectorizer, model_name, metrics, best_params=None):
    """
    Save trained model, vectorizer, and metadata
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    model_filename = MODEL_DIR / f"{model_name}_{timestamp}.pkl"
    vectorizer_filename = MODEL_DIR / f"vectorizer_{timestamp}.pkl"
    metadata_filename = MODEL_DIR / f"{model_name}_{timestamp}_metadata.json"
    
    # Save model
    with open(model_filename, 'wb') as f:
        pickle.dump(model, f)
    print(f"Model saved: {model_filename}")
    
    # Save vectorizer
    with open(vectorizer_filename, 'wb') as f:
        pickle.dump(vectorizer, f)
    print(f"Vectorizer saved: {vectorizer_filename}")
    
    # Save metadata
    metadata = {
        'model_name': model_name,
        'timestamp': timestamp,
        'metrics': metrics,
        'best_params': best_params,
        'model_file': str(model_filename),
        'vectorizer_file': str(vectorizer_filename)
    }
    
    with open(metadata_filename, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    print(f"Metadata saved: {metadata_filename}")
    
    return model_filename, vectorizer_filename, metadata_filename


def main():
    """
    Main training pipeline
    """
    print("="*80)
    print("PUBLIC SERVICE REVIEW ANALYZER - ML MODEL TRAINING")
    print("="*80)
    
    # Load data
    data_path = DATA_DIR / "reviews.csv"
    df = load_and_prepare_data(data_path)
    
    # Split data
    print("\n" + "="*60)
    print("Splitting data...")
    print("="*60)
    X = df['text_cleaned']
    y = df['sentimen']
    
    # Stratified split to maintain class balance
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"Train set: {len(X_train)} samples")
    print(f"Test set: {len(X_test)} samples")
    print(f"\nTrain distribution:\n{y_train.value_counts()}")
    print(f"\nTest distribution:\n{y_test.value_counts()}")
    
    # Create TF-IDF features
    vectorizer, X_train_tfidf, X_test_tfidf = create_tfidf_features(
        X_train, X_test, max_features=5000, ngram_range=(1, 2)
    )
    
    # Train models
    models = {}
    all_metrics = {}
    best_params_dict = {}
    
    # 1. Logistic Regression
    lr_model, lr_params = train_logistic_regression(X_train_tfidf, y_train, use_grid_search=True)
    models['logistic_regression'] = lr_model
    best_params_dict['logistic_regression'] = lr_params
    
    # 2. SVM (Linear SVC)
    svm_model, svm_params = train_svm(X_train_tfidf, y_train, use_grid_search=False)
    models['svm'] = svm_model
    best_params_dict['svm'] = svm_params
    
    # 3. Random Forest
    rf_model, rf_params = train_random_forest(X_train_tfidf, y_train, use_grid_search=False)
    models['random_forest'] = rf_model
    best_params_dict['random_forest'] = rf_params
    
    # 4. Naive Bayes
    nb_model, nb_params = train_naive_bayes(X_train_tfidf, y_train)
    models['naive_bayes'] = nb_model
    best_params_dict['naive_bayes'] = nb_params
    
    # Evaluate all models
    print("\n" + "="*80)
    print("MODEL EVALUATION")
    print("="*80)
    
    class_names = sorted(y_train.unique())
    
    for model_name, model in models.items():
        metrics, y_pred, cm = evaluate_model(model, X_test_tfidf, y_test, model_name)
        all_metrics[model_name] = metrics
        
        # Plot confusion matrix
        cm_path = EVAL_DIR / f"confusion_matrix_{model_name}.png"
        plot_confusion_matrix(cm, class_names, model_name, cm_path)
        
        # Save model
        save_model_and_vectorizer(
            model, vectorizer, model_name, metrics, best_params_dict[model_name]
        )
    
    # Compare models
    print("\n" + "="*80)
    print("MODEL COMPARISON")
    print("="*80)
    
    comparison_df = pd.DataFrame([
        {
            'Model': name,
            'Accuracy': metrics['accuracy'],
            'Precision (Macro)': metrics['precision_macro'],
            'Recall (Macro)': metrics['recall_macro'],
            'F1-Score (Macro)': metrics['f1_macro']
        }
        for name, metrics in all_metrics.items()
    ])
    
    comparison_df = comparison_df.sort_values('F1-Score (Macro)', ascending=False)
    print(comparison_df.to_string(index=False))
    
    # Save comparison
    comparison_path = EVAL_DIR / "model_comparison.csv"
    comparison_df.to_csv(comparison_path, index=False)
    print(f"\nModel comparison saved to {comparison_path}")
    
    # Find best model
    best_model_name = comparison_df.iloc[0]['Model']
    best_f1 = comparison_df.iloc[0]['F1-Score (Macro)']
    
    print("\n" + "="*80)
    print(f"BEST MODEL: {best_model_name}")
    print(f"Macro F1-Score: {best_f1:.4f}")
    print("="*80)
    
    print("\n✓ Training completed successfully!")
    print(f"✓ Models saved in: {MODEL_DIR}")
    print(f"✓ Evaluation results saved in: {EVAL_DIR}")


if __name__ == "__main__":
    main()
