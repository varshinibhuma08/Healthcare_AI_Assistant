
from pypdf import PdfReader


def extract_text_from_pdf(pdf_file):
    """
    Extract text from an uploaded PDF.
    """
    try:
        reader = PdfReader(pdf_file)
        text = ""

        for page in reader.pages:
            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

        return text.strip()

    except Exception as e:
        return f"Error extracting PDF text: {str(e)}"


def summarize_text(text):
    """
    Generate an extractive summary from text.
    """

    if not text or not text.strip():
        return "No text available to summarize."

    try:
        import re
        from collections import Counter

        # Split text into sentences
        sentences = re.split(r'(?<=[.!?])\s+', text)

        sentences = [
            sentence.strip()
            for sentence in sentences
            if len(sentence.split()) > 5
        ]

        if not sentences:
            return text[:1000]

        # Calculate word frequency
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())

        stop_words = {
            "the", "is", "are", "was", "were", "a",
            "an", "and", "or", "of", "to", "in",
            "for", "on", "with", "that", "this",
            "it", "as", "by", "be", "from"
        }

        filtered_words = [
            word for word in words
            if word not in stop_words
        ]

        frequency = Counter(filtered_words)

        # Score each sentence
        sentence_scores = {}

        for index, sentence in enumerate(sentences):
            sentence_words = re.findall(
                r'\b[a-zA-Z]+\b',
                sentence.lower()
            )

            score = sum(
                frequency[word]
                for word in sentence_words
            )

            sentence_scores[index] = score

        # Select important sentences
        number_of_sentences = min(5, len(sentences))

        top_indices = sorted(
            sentence_scores,
            key=sentence_scores.get,
            reverse=True
        )[:number_of_sentences]

        # Preserve original sentence order
        top_indices.sort()

        summary = " ".join(
            sentences[index]
            for index in top_indices
        )

        return summary

    except Exception as e:
        return f"Summarization error: {str(e)}"
