
import re
from retriever import search_medical_info


STOP_WORDS = {
    "what", "is", "are", "the", "a", "an", "of",
    "in", "to", "for", "how", "does", "do", "can",
    "and", "with", "about", "tell", "me", "please",
    "explain", "give", "information", "on"
}


def clean_text(text):
    return re.sub(r"\s+", " ", str(text)).strip()


def generate_answer(query, top_k=3, chat_history=None):

    query = clean_text(query)

    if not query:
        return {
            "answer": "Please enter a healthcare question.",
            "sources": []
        }

    # Understand simple follow-up questions
    follow_up_words = {
        "it", "its", "they", "them", "these",
        "those", "this", "that", "types",
        "symptoms", "causes", "treatment"
    }

    query_words = set(
        re.findall(r"\b[a-zA-Z]+\b", query.lower())
    )

    search_query = query

    if query_words.intersection(follow_up_words) and chat_history:

        previous_questions = [
            clean_text(message.get("content", ""))
            for message in reversed(chat_history)
            if message.get("role") == "user"
        ]

        if previous_questions:
            previous_question = previous_questions[0]
            search_query = previous_question + " " + query

    results = search_medical_info(search_query, top_k)

    if not results:
        return {
            "answer": (
                "I could not find relevant information in "
                "the available medical knowledge database. "
                "Please try a different question."
            ),
            "sources": []
        }

    query_words = {
        word.lower()
        for word in re.findall(r"\b[a-zA-Z]+\b", search_query)
        if word.lower() not in STOP_WORDS
    }

    ranked_sentences = []
    seen_sentences = set()

    for result in results:

        content = clean_text(result.get("content", ""))

        sentences = re.split(
            r"(?<=[.!?])\s+",
            content
        )

        for sentence in sentences:

            sentence = sentence.strip()

            if len(sentence) < 20:
                continue

            sentence_words = {
                word.lower()
                for word in re.findall(
                    r"\b[a-zA-Z]+\b",
                    sentence
                )
            }

            relevance = len(
                query_words.intersection(sentence_words)
            )

            normalized = sentence.lower()

            if normalized in seen_sentences:
                continue

            seen_sentences.add(normalized)

            if relevance > 0:
                ranked_sentences.append(
                    (relevance, sentence)
                )

    ranked_sentences.sort(
        key=lambda item: item[0],
        reverse=True
    )

    selected_sentences = [
        sentence
        for score, sentence in ranked_sentences[:5]
    ]

    if selected_sentences:
        answer = " ".join(selected_sentences)
    else:
        answer = (
            "Relevant documents were retrieved, but "
            "I could not identify a sufficiently relevant "
            "answer. Please try rephrasing your question."
        )

    sources = []
    seen_urls = set()

    for result in results:

        source_url = result.get("source")

        if source_url and source_url not in seen_urls:

            sources.append({
                "title": result.get(
                    "title",
                    "Medical Information"
                ),
                "publisher": result.get(
                    "publisher",
                    "Unknown"
                ),
                "url": source_url
            })

            seen_urls.add(source_url)

    return {
        "answer": answer,
        "sources": sources
    }
