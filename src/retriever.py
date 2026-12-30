
import json
import re
import math

from pathlib import Path
from collections import Counter


# ==========================================
# PROJECT PATH
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

DB_DIR = ROOT / "database" / "vector_store"
METADATA_FILE = DB_DIR / "metadata.json"


# ==========================================
# STOP WORDS
# ==========================================

STOP_WORDS = {
    "what", "is", "are", "the", "a", "an",
    "of", "in", "to", "for", "how", "does",
    "do", "can", "and", "with", "about",
    "tell", "me", "please"
}


# ==========================================
# LOAD MEDICAL DATABASE
# ==========================================

def load_database():

    if not METADATA_FILE.exists():
        raise FileNotFoundError(
            "Medical metadata file was not found!"
        )

    with open(
        METADATA_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        metadata = json.load(file)

    return metadata


# ==========================================
# TEXT PROCESSING
# ==========================================

def tokenize(text):

    words = re.findall(
        r"\b[a-zA-Z]+\b",
        str(text).lower()
    )

    return [
        word for word in words
        if word not in STOP_WORDS
    ]


# ==========================================
# BM25-STYLE DOCUMENT SEARCH
# ==========================================

def search_medical_info(query, top_k=3):

    query_words = tokenize(query)

    if not query_words:
        return []

    metadata = load_database()

    if not metadata:
        return []

    documents = []

    for item in metadata:

        content = item.get("content", "")
        title = item.get("title", "")

        # Include title when searching
        text = title + " " + content

        words = tokenize(text)

        documents.append({
            "data": item,
            "words": words,
            "counts": Counter(words),
            "length": len(words)
        })

    total_docs = len(documents)

    avg_length = (
        sum(doc["length"] for doc in documents)
        / total_docs
    )

    # Calculate document frequency
    document_frequency = Counter()

    for doc in documents:

        for word in set(doc["words"]):
            document_frequency[word] += 1

    ranked_results = []

    k1 = 1.5
    b = 0.75

    for doc in documents:

        score = 0.0

        for word in query_words:

            frequency = doc["counts"].get(word, 0)

            if frequency == 0:
                continue

            df = document_frequency[word]

            idf = math.log(
                1 + (
                    total_docs - df + 0.5
                ) / (df + 0.5)
            )

            denominator = frequency + k1 * (
                1 - b + b * (
                    doc["length"] / max(avg_length, 1)
                )
            )

            word_score = idf * (
                frequency * (k1 + 1)
            ) / denominator

            score += word_score

        if score > 0:

            result = doc["data"].copy()
            result["score"] = float(score)

            ranked_results.append(result)

    # Highest relevance first
    ranked_results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return ranked_results[:top_k]


# ==========================================
# TEST SEARCH
# ==========================================

if __name__ == "__main__":

    questions = [
        "What is diabetes?",
        "What are the types of diabetes?",
        "What is gestational diabetes?"
    ]

    for question in questions:

        print("\n" + "=" * 50)
        print("QUESTION:", question)

        results = search_medical_info(question)

        if not results:
            print("No relevant documents found.")
            continue

        for number, result in enumerate(results, start=1):

            print(f"\nResult {number}")
            print("Title:", result.get("title"))
            print("Relevance Score:", round(result["score"], 4))
            print("Content:", result.get("content", "")[:300])
            print("Source:", result.get("source"))
            print("Publisher:", result.get("publisher"))
