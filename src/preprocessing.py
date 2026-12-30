
import json
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "medlineplus"
    / "medical_knowledge.jsonl"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "medlineplus"
    / "medical_chunks.jsonl"
)

CHUNK_SIZE = 100
OVERLAP = 20


def clean_text(text):
    """Clean unwanted spaces and characters."""

    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\w\s.,;:!?()%-]", "", text)

    return text.strip()


def create_chunks(text, chunk_size=100, overlap=20):
    """Divide text into overlapping word chunks."""

    words = text.split()

    chunks = []

    start = 0

    while start < len(words):

        end = start + chunk_size

        chunk = " ".join(words[start:end])

        chunks.append(chunk)

        if end >= len(words):
            break

        start = end - overlap

    return chunks


def main():

    if not INPUT_FILE.exists():
        print("Medical dataset not found!")
        return

    total_chunks = 0

    with INPUT_FILE.open(
        "r",
        encoding="utf-8"
    ) as infile, OUTPUT_FILE.open(
        "w",
        encoding="utf-8"
    ) as outfile:

        for line in infile:

            record = json.loads(line)

            cleaned_content = clean_text(
                record["content"]
            )

            chunks = create_chunks(
                cleaned_content,
                CHUNK_SIZE,
                OVERLAP
            )

            for index, chunk in enumerate(chunks):

                chunk_record = {
                    "topic": record["topic"],
                    "title": record["title"],
                    "chunk_id": index,
                    "content": chunk,
                    "source": record["source"],
                    "publisher": record["publisher"]
                }

                outfile.write(
                    json.dumps(
                        chunk_record,
                        ensure_ascii=False
                    ) + "\n"
                )

                total_chunks += 1

    print("\n===== PREPROCESSING SUMMARY =====")
    print("Total chunks created:", total_chunks)
    print("Output file:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
