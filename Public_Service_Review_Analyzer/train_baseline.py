from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from preprocess import preprocess

DATA = Path("data/reviews.csv")
OUT = Path("models")
OUT.mkdir(exist_ok=True)

df = pd.read_csv(DATA).dropna(subset=["ulasan", "sentimen"])
df = df[df["sentimen"].isin(["positif", "negatif", "netral"])]
if len(df) < 30 or df["sentimen"].nunique() < 2:
    raise SystemExit("Data berlabel belum cukup. Tambahkan data asli berlabel (disarankan minimal 500).")

X_train, X_test, y_train, y_test = train_test_split(
    df["ulasan"], df["sentimen"], test_size=0.2, random_state=42, stratify=df["sentimen"]
)
model = Pipeline([
    ("tfidf", TfidfVectorizer(preprocessor=preprocess, ngram_range=(1, 2), max_features=20000)),
    ("clf", LogisticRegression(max_iter=1500, class_weight="balanced"))
])
model.fit(X_train, y_train)
pred = model.predict(X_test)
print(classification_report(y_test, pred, digits=4))
print("Confusion matrix:")
print(confusion_matrix(y_test, pred, labels=["negatif", "netral", "positif"]))
import joblib
joblib.dump(model, OUT / "tfidf_logreg.joblib")
print("Model disimpan di models/tfidf_logreg.joblib")
