"""
Text Preprocessing Module untuk Indonesian Sentiment Analysis
Menggunakan Sastrawi untuk stemming bahasa Indonesia yang proper
"""
import re
import string
import pandas as pd
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

# Initialize Sastrawi
stemmer_factory = StemmerFactory()
STEMMER = stemmer_factory.create_stemmer()

stopword_factory = StopWordRemoverFactory()
STOPWORD_REMOVER = stopword_factory.create_stop_word_remover()

# Custom stopwords untuk sentiment analysis (hati-hati jangan remove kata penting)
# Untuk sentiment analysis, kita TIDAK remove negasi dan intensifier
CUSTOM_STOPWORDS = set([
    'yang', 'untuk', 'pada', 'ke', 'para', 'namun', 'menurut', 'antara', 'oleh',
    'saat', 'kali', 'dapat', 'dari', 'dalam', 'akan', 'pada', 'juga', 'dengan', 'untuk',
    'karena', 'ketika', 'hingga', 'setelah', 'sebelum', 'maka', 'sehingga',
    'ada', 'adalah', 'adanya', 'adapun', 'agar', 'akan', 'aku', 'akhir', 
])

# JANGAN remove kata-kata ini karena penting untuk sentiment:
# 'tidak', 'belum', 'bukan', 'jangan' (negasi)
# 'sangat', 'sekali', 'banget', 'amat' (intensifier)

# Slang/informal words normalization untuk bahasa Indonesia
SLANG_DICT = {
    # Common internet slang
    'gak': 'tidak',
    'ga': 'tidak',
    'gk': 'tidak',
    'nggak': 'tidak',
    'ngga': 'tidak',
    'gapapa': 'tidak apa apa',
    'gpp': 'tidak apa apa',
    'yg': 'yang',
    'dgn': 'dengan',
    'utk': 'untuk',
    'krn': 'karena',
    'krna': 'karena',
    'dlm': 'dalam',
    'pd': 'pada',
    'sdh': 'sudah',
    'udh': 'sudah',
    'udah': 'sudah',
    'blm': 'belum',
    'blum': 'belum',
    'tdk': 'tidak',
    'trs': 'terus',
    'hrs': 'harus',
    'tp': 'tapi',
    'sy': 'saya',
    'org': 'orang',
    'thn': 'tahun',
    'bln': 'bulan',
    
    # Performance related
    'lemot': 'lambat',
    'lemoot': 'lambat',
    'lelet': 'lambat',
    'ngelag': 'lag',
    'lag': 'lambat',
    'ngadat': 'error',
    'nge-hang': 'hang',
    'ngehang': 'hang',
    'force close': 'crash',
    'fc': 'crash',
    
    # Quality related
    'oke': 'ok',
    'okey': 'ok',
    'keren': 'bagus',
    'mantap': 'bagus',
    'mantul': 'bagus',
    'mantep': 'bagus',
    'top': 'bagus',
    'ok': 'baik',
    'oks': 'baik',
    'okeh': 'baik',
    'jelek': 'buruk',
    'ancur': 'buruk',
    'parah': 'buruk',
    'ngaco': 'buruk',
    'payah': 'buruk',
    
    # Service related
    'respon': 'tanggap',
    'fast respon': 'cepat tanggap',
    'slow respon': 'lambat tanggap',
    
    # Common expressions
    'thx': 'terima kasih',
    'thanks': 'terima kasih',
    'thankyou': 'terima kasih',
    'mksh': 'terima kasih',
    'makasi': 'terima kasih',
    'makasih': 'terima kasih',
    'thank': 'terima kasih',
    'tq': 'terima kasih',
    'tysm': 'terima kasih',
    'pls': 'tolong',
    'plz': 'tolong',
    'pliss': 'tolong',
    
    # Emotions
    'kcewa': 'kecewa',
    'ksel': 'kesal',
    'bete': 'kesal',
    'nyebelin': 'menjengkelkan',
    'bgs': 'bagus',
    'bgus': 'bagus',
    'bgd': 'banget',
    'bgt': 'banget',
    'bngett': 'banget',
    'bener': 'benar',
    'bnr': 'benar',
    
    # Technical
    'update': 'pembaruan',
    'restart': 'mulai ulang',
    'reinstall': 'install ulang',
    'install': 'pasang',
    'uninstall': 'hapus',
    'download': 'unduh',
    'upload': 'unggah',
    'login': 'masuk',
    'logout': 'keluar',
    'sign in': 'masuk',
    'sign up': 'daftar',
    'bug': 'kutu',
    'error': 'kesalahan',
    'loading': 'memuat',
}


def normalize_slang(text):
    """
    Normalize Indonesian slang words
    """
    words = text.split()
    normalized = []
    for word in words:
        # Check if word is in slang dict
        normalized_word = SLANG_DICT.get(word.lower(), word)
        normalized.append(normalized_word)
    return ' '.join(normalized)


def remove_urls(text):
    """Remove URLs from text"""
    return re.sub(r'https?://\S+|www\.\S+', ' ', text)


def remove_mentions_hashtags(text):
    """Remove @mentions and #hashtags"""
    text = re.sub(r'@\w+', ' ', text)
    text = re.sub(r'#\w+', ' ', text)
    return text


def remove_emojis(text):
    """
    Remove emojis from text
    For sentiment analysis, you might want to keep emojis and analyze them separately
    """
    emoji_pattern = re.compile("["
        u"\U0001F600-\U0001F64F"  # emoticons
        u"\U0001F300-\U0001F5FF"  # symbols & pictographs
        u"\U0001F680-\U0001F6FF"  # transport & map symbols
        u"\U0001F1E0-\U0001F1FF"  # flags (iOS)
        u"\U00002702-\U000027B0"
        u"\U000024C2-\U0001F251"
        "]+", flags=re.UNICODE)
    return emoji_pattern.sub(r' ', text)


def remove_numbers(text):
    """Remove numbers"""
    return re.sub(r'\d+', ' ', text)


def remove_punctuation(text):
    """Remove punctuation but keep important ones for sentiment"""
    # Keep ! and ? as they can indicate sentiment
    text = text.replace('!', ' exclam ')
    text = text.replace('?', ' quest ')
    # Remove other punctuation
    return text.translate(str.maketrans('', '', string.punctuation.replace('!', '').replace('?', '')))


def clean_whitespace(text):
    """Remove extra whitespaces"""
    return re.sub(r'\s+', ' ', text).strip()


def preprocess_text(text, 
                   lowercase=True,
                   remove_url=True,
                   remove_mention=True,
                   remove_emoji=True,
                   remove_number=True,
                   normalize_slang_words=True,
                   remove_punct=True,
                   remove_stopwords=False,  # Default False for sentiment analysis
                   apply_stemming=False):   # Default False, enable for feature extraction
    """
    Comprehensive text preprocessing for Indonesian sentiment analysis
    
    Parameters:
    - text: input text string
    - lowercase: convert to lowercase
    - remove_url: remove URLs
    - remove_mention: remove @mentions and #hashtags
    - remove_emoji: remove emojis
    - remove_number: remove numbers
    - normalize_slang_words: normalize Indonesian slang
    - remove_punct: remove punctuation
    - remove_stopwords: remove stopwords (careful with sentiment words!)
    - apply_stemming: apply Sastrawi stemming
    
    Returns:
    - processed text string
    """
    if not isinstance(text, str):
        return ""
    
    # Lowercase
    if lowercase:
        text = text.lower()
    
    # Remove URLs
    if remove_url:
        text = remove_urls(text)
    
    # Remove mentions and hashtags
    if remove_mention:
        text = remove_mentions_hashtags(text)
    
    # Remove emojis
    if remove_emoji:
        text = remove_emojis(text)
    
    # Remove numbers
    if remove_number:
        text = remove_numbers(text)
    
    # Normalize slang
    if normalize_slang_words:
        text = normalize_slang(text)
    
    # Remove punctuation
    if remove_punct:
        text = remove_punctuation(text)
    
    # Clean whitespace
    text = clean_whitespace(text)
    
    # Remove stopwords (be careful!)
    if remove_stopwords:
        words = text.split()
        words = [w for w in words if w not in CUSTOM_STOPWORDS]
        text = ' '.join(words)
    
    # Apply stemming
    if apply_stemming:
        text = STEMMER.stem(text)
    
    # Final cleanup
    text = clean_whitespace(text)
    
    return text


def preprocess_dataframe(df, text_column='ulasan', 
                        output_column='text_cleaned',
                        **preprocess_kwargs):
    """
    Apply preprocessing to entire dataframe
    
    Parameters:
    - df: pandas DataFrame
    - text_column: name of column containing text
    - output_column: name of output column
    - **preprocess_kwargs: arguments to pass to preprocess_text()
    
    Returns:
    - DataFrame with new cleaned text column
    """
    df = df.copy()
    df[output_column] = df[text_column].apply(
        lambda x: preprocess_text(x, **preprocess_kwargs)
    )
    return df


# Legacy function for backward compatibility
def preprocess(text):
    """Simple preprocessing function (legacy)"""
    return preprocess_text(text, 
                          normalize_slang_words=True,
                          remove_stopwords=False,
                          apply_stemming=False)


if __name__ == "__main__":
    # Test preprocessing
    test_texts = [
        "Aplikasi mantap bgt! Gk ada lag sama sekali 👍",
        "Lemot bngett, udh coba berkali2 ttp ga bisa login 😡",
        "Bagaimana cara reset password? Sy lupa password sy",
        "Thx ya, aplikasinya keren dan sangat membantu!",
        "ERROR terus!!! Kapan diperbaiki??? @DevTeam",
        "Update terbaru malah bikin aplikasi jadi ngadat",
    ]
    
    print("="*60)
    print("PREPROCESSING TEST")
    print("="*60)
    
    for i, text in enumerate(test_texts, 1):
        print(f"\n{i}. Original:")
        print(f"   {text}")
        print(f"   Cleaned:")
        cleaned = preprocess_text(text, 
                                 normalize_slang_words=True,
                                 remove_stopwords=False,
                                 apply_stemming=False)
        print(f"   {cleaned}")
    
    print("\n" + "="*60)
    print("Preprocessing module ready!")
    print("="*60)
