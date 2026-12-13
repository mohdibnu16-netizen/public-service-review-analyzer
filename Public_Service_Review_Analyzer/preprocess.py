import re
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

_stopwords = set(StopWordRemoverFactory().get_stop_words())

SLANG = {
    "gak": "tidak", "ga": "tidak", "nggak": "tidak",
    "lemot": "lambat", "bgt": "banget", "aplikasinya": "aplikasi"
}

def preprocess(text):
    text = str(text).lower()
    text = re.sub(r"https?://\\S+|www\\.\\S+", " ", text)
    text = re.sub(r"[^a-z\\s]", " ", text)
    tokens = [SLANG.get(t, t) for t in text.split()]
    tokens = [t for t in tokens if t not in _stopwords]
    return " ".join(tokens)
