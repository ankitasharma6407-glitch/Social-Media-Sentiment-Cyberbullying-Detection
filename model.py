import pickle
import re
from textblob import TextBlob
from preprocess import clean_text

# ===========================
# LOAD MODELS SAFELY
# ===========================
try:
    with open("sentiment_model.pkl", "rb") as f:
        sentiment_model = pickle.load(f)
    with open("bullying_model.pkl", "rb") as f:
        bullying_model = pickle.load(f)
    with open("vectorizer.pkl", "rb") as f:
        vectorizer = pickle.load(f)
    print("[OK] Models loaded successfully")
except Exception:
    sentiment_model = None
    bullying_model = None
    vectorizer = None
    print("[WARNING] Models not found, using rule-based only")

bullying_keywords = [
    'stupid', 'idiot', 'dumb', 'moron', 'useless', 'worthless',
    'loser', 'pathetic', 'disgusting', 'ugly', 'trash',
    'kill yourself', 'die', 'go to hell', 'ghatiya', 'joker', 'nalla',
    'jalkukuda', 'chutiya', 'gandu', 'harami', 'bewakoof', 'gadha'
]

# ===========================
# SENTIMENT (HYBRID)
# ===========================

def get_sentiment(text):
    analysis = TextBlob(text)
    polarity = analysis.sentiment.polarity

    if polarity > 0.2:
        return "positive", round(polarity, 3)
    elif polarity < -0.2:
        return "negative", round(abs(polarity), 3)
    else:
        return "neutral", 0.5

# ===========================
# BULLYING DETECTION
# ===========================

def detect_bullying_rule(text):
    text = text.lower()
    for word in bullying_keywords:
        if re.search(r"\b" + re.escape(word) + r"\b", text):
            return "yes", 0.95
    return "no", 0.05

# ===========================
# FINAL PREDICT
# ===========================

def predict(text):
    clean = clean_text(text)

    if vectorizer is not None and sentiment_model is not None:
        try:
            vec = vectorizer.transform([clean])
            sentiment = sentiment_model.predict(vec)[0]
            s_prob = float(max(sentiment_model.predict_proba(vec)[0]))
        except Exception:
            sentiment, s_prob = get_sentiment(text)
    else:
        sentiment, s_prob = get_sentiment(text)

    rule_label, rule_prob = detect_bullying_rule(text)

    if vectorizer is not None and bullying_model is not None:
        try:
            vec = vectorizer.transform([clean])
            ml_label = bullying_model.predict(vec)[0]
            ml_prob = float(max(bullying_model.predict_proba(vec)[0]))
        except Exception:
            ml_label, ml_prob = rule_label, rule_prob

        if rule_label == "yes":
            bullying_label = "yes"
            bullying_prob = max(ml_prob, rule_prob)
        else:
            bullying_label = ml_label
            bullying_prob = ml_prob
    else:
        bullying_label, bullying_prob = rule_label, rule_prob

    return sentiment, bullying_label, s_prob, bullying_prob

# ===========================
# HELPER UTILITIES
# ===========================

def get_toxic_words(text):
    found = []
    text = text.lower()
    for word in bullying_keywords:
        if re.search(r"\b" + re.escape(word) + r"\b", text):
            found.append(word)
    return found
