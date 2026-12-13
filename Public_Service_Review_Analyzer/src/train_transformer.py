"""
Training IndoBERT/Transformer Model untuk Sentiment Analysis
Template script - requires transformers library and GPU for efficient training

NOTE: This script is a template for future implementation.
Training transformer models requires significant computational resources.
Recommended to run on Google Colab or cloud GPU instances.
"""
import pandas as pd
import numpy as np
from pathlib import Path
import torch
from torch.utils.data import Dataset, DataLoader
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, f1_score
import warnings
warnings.filterwarnings('ignore')

# Check if transformers is installed
try:
    from transformers import (
        AutoTokenizer, 
        AutoModelForSequenceClassification,
        TrainingArguments,
        Trainer,
        EarlyStoppingCallback
    )
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    print("⚠️ transformers library not installed.")
    print("Install with: pip install transformers torch")

from preprocess import preprocess_text

# Paths
DATA_DIR = Path(__file__).parent.parent / "data"
MODEL_DIR = Path(__file__).parent.parent / "models"
EVAL_DIR = Path(__file__).parent.parent / "evaluation"

# Model configuration
PRETRAINED_MODEL = "indobenchmark/indobert-base-p1"  # IndoBERT
# Alternative models:
# - "indolem/indobert-base-uncased"
# - "cahya/bert-base-indonesian-1.5G"
# - "LazarusNLP/IndoBERT-base"

MAX_LENGTH = 128
BATCH_SIZE = 16
LEARNING_RATE = 2e-5
NUM_EPOCHS = 3
WEIGHT_DECAY = 0.01


class SentimentDataset(Dataset):
    """
    Custom Dataset for sentiment analysis
    """
    def __init__(self, texts, labels, tokenizer, max_length=128):
        self.texts = texts
        self.labels = labels
        self.tokenizer = tokenizer
        self.max_length = max_length
    
    def __len__(self):
        return len(self.texts)
    
    def __getitem__(self, idx):
        text = str(self.texts[idx])
        label = self.labels[idx]
        
        encoding = self.tokenizer(
            text,
            add_special_tokens=True,
            max_length=self.max_length,
            padding='max_length',
            truncation=True,
            return_attention_mask=True,
            return_tensors='pt'
        )
        
        return {
            'input_ids': encoding['input_ids'].flatten(),
            'attention_mask': encoding['attention_mask'].flatten(),
            'labels': torch.tensor(label, dtype=torch.long)
        }


def load_and_prepare_data():
    """
    Load and prepare dataset for transformer training
    """
    print("Loading data...")
    df = pd.read_csv(DATA_DIR / "reviews.csv")
    
    # Filter binary classification (positif vs negatif)
    df = df[df['sentimen'].isin(['positif', 'negatif'])].copy()
    
    # Preprocess text (light preprocessing for BERT)
    print("Preprocessing text...")
    df['text_cleaned'] = df['ulasan'].apply(
        lambda x: preprocess_text(
            x,
            lowercase=True,
            remove_url=True,
            remove_emoji=True,
            normalize_slang_words=True,
            remove_punct=False,  # Keep punctuation for BERT
            remove_stopwords=False,  # Keep stopwords
            apply_stemming=False  # No stemming for BERT
        )
    )
    
    # Encode labels
    label_map = {'negatif': 0, 'positif': 1}
    df['label'] = df['sentimen'].map(label_map)
    
    print(f"Dataset size: {len(df)}")
    print(f"Label distribution:\n{df['sentimen'].value_counts()}")
    
    return df


def compute_metrics(eval_pred):
    """
    Compute metrics for evaluation
    """
    predictions, labels = eval_pred
    predictions = np.argmax(predictions, axis=1)
    
    f1_macro = f1_score(labels, predictions, average='macro')
    
    return {
        'f1_macro': f1_macro
    }


def train_transformer_model():
    """
    Train transformer model (IndoBERT)
    """
    if not TRANSFORMERS_AVAILABLE:
        print("❌ Cannot train: transformers library not installed")
        return
    
    # Check CUDA availability
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    if device.type == 'cpu':
        print("⚠️ WARNING: Training on CPU will be very slow!")
        print("Consider using Google Colab with GPU or cloud GPU instance.")
        response = input("Continue training on CPU? (y/n): ")
        if response.lower() != 'y':
            print("Training cancelled.")
            return
    
    # Load data
    df = load_and_prepare_data()
    
    # Split data
    train_df, test_df = train_test_split(
        df, 
        test_size=0.2, 
        random_state=42, 
        stratify=df['label']
    )
    
    print(f"Train size: {len(train_df)}")
    print(f"Test size: {len(test_df)}")
    
    # Load tokenizer and model
    print(f"Loading {PRETRAINED_MODEL}...")
    tokenizer = AutoTokenizer.from_pretrained(PRETRAINED_MODEL)
    model = AutoModelForSequenceClassification.from_pretrained(
        PRETRAINED_MODEL,
        num_labels=2
    ).to(device)
    
    # Create datasets
    train_dataset = SentimentDataset(
        train_df['text_cleaned'].values,
        train_df['label'].values,
        tokenizer,
        MAX_LENGTH
    )
    
    test_dataset = SentimentDataset(
        test_df['text_cleaned'].values,
        test_df['label'].values,
        tokenizer,
        MAX_LENGTH
    )
    
    # Training arguments
    training_args = TrainingArguments(
        output_dir=str(MODEL_DIR / "indobert_checkpoints"),
        num_train_epochs=NUM_EPOCHS,
        per_device_train_batch_size=BATCH_SIZE,
        per_device_eval_batch_size=BATCH_SIZE,
        learning_rate=LEARNING_RATE,
        weight_decay=WEIGHT_DECAY,
        warmup_steps=100,
        logging_dir=str(EVAL_DIR / "logs"),
        logging_steps=50,
        evaluation_strategy="steps",
        eval_steps=100,
        save_strategy="steps",
        save_steps=100,
        save_total_limit=2,
        load_best_model_at_end=True,
        metric_for_best_model="f1_macro",
        greater_is_better=True,
        report_to="none",  # Disable wandb/tensorboard
    )
    
    # Initialize Trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=test_dataset,
        compute_metrics=compute_metrics,
        callbacks=[EarlyStoppingCallback(early_stopping_patience=3)]
    )
    
    # Train model
    print("\n" + "="*60)
    print("STARTING TRAINING")
    print("="*60)
    
    trainer.train()
    
    # Evaluate
    print("\n" + "="*60)
    print("EVALUATING MODEL")
    print("="*60)
    
    eval_results = trainer.evaluate()
    print(f"Evaluation results: {eval_results}")
    
    # Detailed predictions
    predictions = trainer.predict(test_dataset)
    y_pred = np.argmax(predictions.predictions, axis=1)
    y_true = test_df['label'].values
    
    # Classification report
    print("\nClassification Report:")
    target_names = ['negatif', 'positif']
    print(classification_report(y_true, y_pred, target_names=target_names))
    
    # Confusion matrix
    cm = confusion_matrix(y_true, y_pred)
    print("\nConfusion Matrix:")
    print(cm)
    
    # Save model
    model_path = MODEL_DIR / "indobert_sentiment"
    model.save_pretrained(model_path)
    tokenizer.save_pretrained(model_path)
    print(f"\n✓ Model saved to {model_path}")
    
    return model, tokenizer, eval_results


def predict_with_transformer(text, model_path):
    """
    Predict sentiment using trained transformer model
    
    Example:
        model_path = "models/indobert_sentiment"
        text = "Aplikasi sangat bagus dan mudah digunakan"
        prediction, confidence = predict_with_transformer(text, model_path)
    """
    if not TRANSFORMERS_AVAILABLE:
        raise ImportError("transformers library not installed")
    
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    
    # Load model and tokenizer
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    model = AutoModelForSequenceClassification.from_pretrained(model_path).to(device)
    model.eval()
    
    # Preprocess
    text_cleaned = preprocess_text(
        text,
        lowercase=True,
        remove_url=True,
        remove_emoji=True,
        normalize_slang_words=True,
        remove_punct=False,
        remove_stopwords=False,
        apply_stemming=False
    )
    
    # Tokenize
    inputs = tokenizer(
        text_cleaned,
        add_special_tokens=True,
        max_length=MAX_LENGTH,
        padding='max_length',
        truncation=True,
        return_tensors='pt'
    ).to(device)
    
    # Predict
    with torch.no_grad():
        outputs = model(**inputs)
        probs = torch.softmax(outputs.logits, dim=1)
        confidence, pred_label = torch.max(probs, dim=1)
    
    label_map = {0: 'negatif', 1: 'positif'}
    prediction = label_map[pred_label.item()]
    confidence_score = confidence.item()
    
    return prediction, confidence_score


if __name__ == "__main__":
    print("="*80)
    print("INDOBERT TRANSFORMER MODEL TRAINING")
    print("="*80)
    print()
    print("⚠️ REQUIREMENTS:")
    print("- transformers library: pip install transformers")
    print("- PyTorch: pip install torch")
    print("- GPU recommended (training on CPU is very slow)")
    print("- ~8GB GPU memory recommended")
    print()
    print("💡 TIP: Use Google Colab for free GPU:")
    print("   https://colab.research.google.com/")
    print()
    
    if not TRANSFORMERS_AVAILABLE:
        print("❌ Please install transformers first:")
        print("   pip install transformers torch")
    else:
        response = input("Start training? (y/n): ")
        if response.lower() == 'y':
            train_transformer_model()
        else:
            print("Training cancelled.")
            print()
            print("📚 To use this script:")
            print("1. Install dependencies: pip install transformers torch")
            print("2. Run: python src/train_transformer.py")
            print("3. Wait for training to complete (~30min on GPU)")
            print("4. Use trained model for predictions")
