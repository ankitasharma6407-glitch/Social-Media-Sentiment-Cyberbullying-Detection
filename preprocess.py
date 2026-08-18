import re
import nltk
from nltk.corpus import stopwords

nltk.download('stopwords', quiet=True)
stop_words = set(stopwords.words('english'))

# ===============================
# CLEAN FUNCTION
# ===============================
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r'http\S+', '', text)
    text = re.sub(r'[^a-zA-Z\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    words = text.split()
    words = [word for word in words if word not in stop_words]
    return " ".join(words)

# ===============================
# OPTIONAL DATASET BUILDING
# ===============================
files = [
    "dataset.csv",
    "dataset1.csv",
    "dataset2.csv",
    "dataset3.csv",
    "dataset4.csv",
    "dataset5.csv",
    "hinglish_dataset.csv",
    "bullying_dataset.csv"
]

bully_words = [
    "idiot", "stupid", "kill", "hate", "ugly",
    "loser", "worthless", "die", "shut", "disgusting",
    "pathetic", "retarded", "moron", "trash", "dumb"
]

def detect_bullying(text):
    words = text.split()
    for word in words:
        if word in bully_words:
            return "yes"
    return "no"


def build_final_dataset():
    import pandas as pd
    df_list = []
    for file in files:
        try:
            temp = pd.read_csv(file, encoding='utf-8')
        except Exception:
            try:
                temp = pd.read_csv(file, encoding='latin1')
            except Exception:
                print(f"⚠ Failed to read {file}")
                continue

        print(f"Processing: {file}")

        if len(temp.columns) == 1:
            print(f"⚠ Skipping {file} (invalid format)")
            continue

        if 'comment' in temp.columns:
            temp = temp.rename(columns={'comment': 'text'})
        if 'tweet' in temp.columns:
            temp = temp.rename(columns={'tweet': 'text'})
        if 'review' in temp.columns:
            temp = temp.rename(columns={'review': 'text'})

        if 'text' in temp.columns and 'sentiment' in temp.columns:
            temp = temp[['text', 'sentiment']]
            df_list.append(temp)

    if not df_list:
        print("No valid dataset files found.")
        return None

    df = pd.concat(df_list, ignore_index=True)
    df['text'] = df['text'].apply(clean_text)
    df['bullying'] = df['text'].apply(detect_bullying)
    df.dropna(inplace=True)
    df.to_csv("final_dataset.csv", index=False)
    print("✅ Final dataset ready!")
    return df


if __name__ == '__main__':
    build_final_dataset()
