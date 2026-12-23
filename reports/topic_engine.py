
import re
from collections import Counter


def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s&'-]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def extract_topics(syllabus):
    """
    Treat each meaningful syllabus line as a topic.
    Supports numbered lists and bullet points.
    """
    topics = []

    for line in syllabus.splitlines():
        line = re.sub(r"^\s*(?:[-*•]|\d+[.)])\s*", "", line)
        line = line.strip()

        if len(line.split()) < 2:
            continue

        if line.lower() not in [t.lower() for t in topics]:
            topics.append(line)

    return topics


def analyse_material(syllabus, documents):
    topics = extract_topics(syllabus)
    evidence = []

    for document in documents:
        evidence.append({
            "name": document["name"],
            "text": clean_text(document["text"])
        })

    results = []

    for topic in topics:
        normalized = clean_text(topic)
        words = set(normalized.split())

        if not words:
            continue

        matching_docs = []
        total_matches = 0

        for document in evidence:
            text = document["text"]
            matches = sum(
                1 for word in words
                if len(word) > 2 and re.search(
                    r"\b" + re.escape(word) + r"\b", text
                )
            )

            if matches:
                matching_docs.append(document["name"])
                total_matches += matches

        coverage = total_matches / max(len(words), 1)

        # Transparent baseline priority:
        # Every topic begins equally. Document evidence
        # increases its relative revision priority.
        priority = min(100, round(35 + coverage * 65))

        reason = (
            "Supported by uploaded study material."
            if matching_docs
            else "Included in your syllabus; no uploaded document evidence found."
        )

        results.append({
            "topic": topic,
            "priority": priority,
            "reason": reason,
            "evidence": matching_docs,
        })

    results.sort(
        key=lambda item: item["priority"],
        reverse=True
    )

    for rank, item in enumerate(results, start=1):
        item["rank"] = rank

    limitations = (
        "This is an early evidence-based revision ranking. "
        "It is not an exam prediction or probability estimate. "
        "Keyword matching may miss synonyms and related concepts. "
        "Uploaded documents are supporting evidence, not proof "
        "of future exam weightage."
    )

    return {
        "topics": results[:10],
        "limitations": limitations
    }
