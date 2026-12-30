
import json
import pickle
import numpy as np
import faiss

from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize

# Project directories
ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    ROOT / "data" / "processed"
    / "medlineplus" / "medical_chunks.jsonl"
)

DB_DIR = ROOT / "database" / "vector_store"

DB_DIR.mkdir(parents=True, exist_ok=True)

INDEX_FILE = DB_DIR / "medical_index.faiss"
VECTORIZER_FILE = DB_DIR / "tfidf_vectorizer.pkl"
METADATA_FILE = DB_DIR / "metadata.json"


def main():

    if not INPUT_FILE.exists():
        print("Medical chunks file not found!")
        return

    documents = []

    # Read medical chunks
    with INPUT_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            record = json.loads(line)

            if record.get("content", "").strip():
                documents.append(record)

    if not documents:
        print("No medical documents found!")
        return

    texts = [
        record["content"] for record in documents
    ]

    print("Total documents:", len(texts))

    # Convert text into numerical vectors
    vectorizer = TfidfVectorizer(
        max_features=5000,
        stop_words="english"
    )

    vectors = vectorizer.fit_transform(texts)

    # Convert sparse vectors to FAISS-compatible format
    dense_vectors = vectors.toarray().astype("float32")

    # Normalize vectors
    dense_vectors = normalize(
        dense_vectors,
        norm="l2"
    ).astype("float32")

    # Create FAISS index
    dimension = dense_vectors.shape[1]

    index = faiss.IndexFlatIP(dimension)

    index.add(dense_vectors)

    # Save vector index
    faiss.write_index(index, str(INDEX_FILE))

    # Save vectorizer
    with VECTORIZER_FILE.open("wb") as file:
        pickle.dump(vectorizer, file)

    # Save document metadata
    with METADATA_FILE.open(
        "w", encoding="utf-8"
    ) as file:

        json.dump(
            documents,
            file,
            ensure_ascii=False,
            indent=2
        )

    print("\n===== VECTOR DATABASE SUMMARY =====")
    print("Documents indexed:", index.ntotal)
    print("Vector dimensions:", dimension)
    print("FAISS index saved:", INDEX_FILE)
    print("Vectorizer saved:", VECTORIZER_FILE)
    print("Metadata saved:", METADATA_FILE)


if __name__ == "__main__":
    main()
