
import requests
import xml.etree.ElementTree as ET
import json
import re
import html
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DIR = PROJECT_ROOT / "data" / "raw" / "medlineplus"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / "medlineplus"

RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

API_URL = "https://wsearch.nlm.nih.gov/ws/query"

TOPICS = [
    "diabetes",
    "asthma",
    "anemia",
    "heart health",
    "nutrition"
]


def clean_html(text):
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def collect_topic(topic):

    print(f"\nCollecting: {topic}")

    params = {
        "db": "healthTopics",
        "term": topic,
        "rettype": "brief",
        "retmax": 5,
        "tool": "HealthcareAIAssistant"
    }

    response = requests.get(
        API_URL,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    safe_name = topic.replace(" ", "_")

    xml_path = RAW_DIR / f"{safe_name}.xml"

    xml_path.write_text(
        response.text,
        encoding="utf-8"
    )

    root = ET.fromstring(response.content)

    records = []

    for document in root.findall(".//document"):

        contents = {}

        for content in document.findall("content"):

            name = content.attrib.get("name", "")
            value = "".join(content.itertext()).strip()

            if name not in contents:
                contents[name] = []

            contents[name].append(value)

        title = contents.get("title", [""])[0]

        summary = contents.get(
            "FullSummary",
            [""]
        )[0]

        if not summary:
            summary = contents.get("snippet", [""])[0]

        source_url = document.attrib.get("url", "")

        if title and summary and source_url:

            records.append({
                "topic": topic,
                "title": clean_html(title),
                "content": clean_html(summary),
                "source": source_url,
                "publisher": "MedlinePlus - National Library of Medicine"
            })

    print(f"Records collected: {len(records)}")

    return records


def main():

    all_records = []

    for topic in TOPICS:

        try:
            records = collect_topic(topic)
            all_records.extend(records)

        except requests.RequestException as error:
            print(f"Network error for {topic}: {error}")

        except ET.ParseError as error:
            print(f"XML parsing error for {topic}: {error}")

        time.sleep(2)

    unique_records = {}

    for record in all_records:
        unique_records[record["source"]] = record

    output_path = (
        PROCESSED_DIR / "medical_knowledge.jsonl"
    )

    with output_path.open(
        "w",
        encoding="utf-8"
    ) as file:

        for record in unique_records.values():

            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

    print("\n===== COLLECTION SUMMARY =====")

    print(f"Total unique records: {len(unique_records)}")

    print(f"Output file: {output_path}")


if __name__ == "__main__":
    main()
