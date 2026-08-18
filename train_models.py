print("🚀 Script started")

import pandas as pd
import pickle

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

# ===============================
# LOAD DATA
# ===============================
print("📂 Loading dataset...")
df = pd.read_csv("final_dataset.csv")

print("✅ Data loaded:", df.shape)
print(df.head())

# ===============================
# CHECK REQUIRED COLUMNS
# ===============================
if not all(col in df.columns for col in ['text', 'sentiment', 'bullying']):
    print("❌ ERROR: Required columns missing!")
    print("Columns found:", df.columns)
    exit()

# ===============================
# 🔥 FULL CLEANING FIX
# ===============================

# remove NaN
df = df.dropna(subset=['text'])

# convert to string
df['text'] = df['text'].astype(str)

# remove empty strings
df = df[df['text'].str.strip() != ""]

# remove 'nan' string values
df = df[df['text'] != "nan"]

print("🧹 After cleaning:", df.shape)

# ===============================
# FEATURES & LABELS
# ===============================
X = df['text']
y_sentiment = df['sentiment']
y_bully = df['bullying']

# ===============================
# TEXT VECTORIZATION
# ===============================
print("🔄 Vectorizing text...")
vectorizer = TfidfVectorizer(max_features=5000)
X_vec = vectorizer.fit_transform(X)

# ===============================
# TRAIN SENTIMENT MODEL
# ===============================
print("🤖 Training Sentiment Model...")
sentiment_model = LogisticRegression(max_iter=200)
sentiment_model.fit(X_vec, y_sentiment)

# ===============================
# TRAIN BULLYING MODEL
# ===============================
print("🤖 Training Bullying Model...")
bully_model = LogisticRegression(max_iter=200)
bully_model.fit(X_vec, y_bully)

# ===============================
# SAVE MODELS
# ===============================
print("💾 Saving models...")

pickle.dump(vectorizer, open("vectorizer.pkl", "wb"))
pickle.dump(sentiment_model, open("sentiment_model.pkl", "wb"))
pickle.dump(bully_model, open("bully_model.pkl", "wb"))

print("✅ All models saved successfully!")

# ===============================
# QUICK TEST
# ===============================
print("\n🧪 Testing model...")

test_text = ["you are stupid", "i love this app", "this is okay"]

test_vec = vectorizer.transform(test_text)

sent_pred = sentiment_model.predict(test_vec)
bully_pred = bully_model.predict(test_vec)

for i in range(len(test_text)):
    print("\nText:", test_text[i])
    print("Sentiment:", sent_pred[i])
    print("Bullying:", bully_pred[i])