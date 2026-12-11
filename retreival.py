
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA_PATH = "data/knowledge.csv"

# Records that must never be used as trusted answers
BLOCKED_IDS = {
    "L19", "L48",  # Malicious / unverified content
    "L114", "L120",  # Other Pakistani regions
    "L122", "L123", "L124", "L125"  # India
}

def load_knowledge():
    df = pd.read_csv(DATA_PATH).fillna("")

    # Remove blocked records
    df = df[~df["id"].isin(BLOCKED_IDS)].copy()

    # Search using title and text
    df["search_text"] = (
        df["title"].astype(str) + " " + df["text"].astype(str)
    )

    return df


def search_knowledge(question, top_k=5):
    df = load_knowledge()

    if df.empty:
        return df

    vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words="english",
        ngram_range=(1, 2)
    )

    matrix = vectorizer.fit_transform(df["search_text"])
    question_vector = vectorizer.transform([question])

    scores = cosine_similarity(question_vector, matrix).flatten()

    df["score"] = scores
    results = df[df["score"] > 0].sort_values(
        by="score", ascending=False
    )

    return results.head(top_k)[
        ["id", "title", "text", "source_url", "score"]
    ]


if __name__ == "__main__":
    question = input("Ask a licence question: ")
    results = search_knowledge(question)

    if results.empty:
        print("\nNo relevant information found.")
    else:
        for _, row in results.iterrows():
            print(f"\nID: {row['id']}")
            print(f"Title: {row['title']}")
            print(f"Information: {row['text']}")
            print(f"Relevance: {row['score']:.3f}")
