
import re
import math
from collections import Counter

from resume_parser import parse_resume, extract_text_from_pdf


# 1. TEXT PREPROCESSING

def preprocess_text(text):

    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)

    stop_words = {
        "i", "am", "is", "are", "the", "a", "an",
        "and", "with", "have", "has", "of", "in",
        "to", "for", "my", "me", "we"
    }

    words = text.split()

    return [
        word for word in words
        if word not in stop_words
    ]


# 2. TF-IDF CALCULATION

def calculate_tfidf(documents):

    total_documents = len(documents)

    word_lists = [
        preprocess_text(document)
        for document in documents
    ]

    all_words = set()

    for words in word_lists:
        all_words.update(words)

    vectors = []

    for words in word_lists:

        word_count = Counter(words)
        total_words = len(words)

        vector = {}

        for word in all_words:

            tf = word_count[word] / total_words if total_words else 0

            document_count = sum(
                1 for doc in word_lists
                if word in doc
            )

            idf = math.log(
                (1 + total_documents) /
                (1 + document_count)
            ) + 1

            vector[word] = tf * idf

        vectors.append(vector)

    return vectors


# 3. COSINE SIMILARITY

def calculate_similarity(vector1, vector2):

    dot_product = sum(
        vector1[word] * vector2[word]
        for word in vector1
    )

    length1 = math.sqrt(
        sum(value ** 2 for value in vector1.values())
    )

    length2 = math.sqrt(
        sum(value ** 2 for value in vector2.values())
    )

    if length1 == 0 or length2 == 0:
        return 0

    return (dot_product / (length1 * length2)) * 100


# 4. CANDIDATE SCORING

def calculate_scores(
    candidate,
    similarity,
    required_skills,
    required_education,
    required_experience
):

    candidate_skills = [
        skill.lower() for skill in candidate["skills"]
    ]

    matched_skills = [
        skill for skill in required_skills
        if skill.lower() in candidate_skills
    ]

    skills_score = (
        len(matched_skills) / len(required_skills) * 100
        if required_skills else 0
    )

    education_score = (
        100 if required_education.lower()
        in [edu.lower() for edu in candidate["education"]]
        else 0
    )

    experience_text = candidate["experience"].lower()

    match = re.search(
        r"(\d+(?:\.\d+)?)\s*(?:years?|yrs?)",
        experience_text
    )

    candidate_experience = (
        float(match.group(1)) if match else 0
    )

    if required_experience > 0:

        experience_score = min(
            (candidate_experience / required_experience) * 100,
            100
        )

    else:
        experience_score = 100

    final_score = (
        skills_score * 0.40 +
        education_score * 0.20 +
        experience_score * 0.20 +
        similarity * 0.20
    )

    return {
        "matched_skills": matched_skills,
        "skills_score": round(skills_score, 2),
        "education_score": round(education_score, 2),
        "experience_score": round(experience_score, 2),
        "similarity_score": round(similarity, 2),
        "final_score": round(final_score, 2)
    }


# 5. CANDIDATE CLASSIFICATION

def classify_candidate(score):

    if score >= 80:
        return "Highly Suitable"

    elif score >= 60:
        return "Moderately Suitable"

    else:
        return "Less Suitable"


# 6. MAIN ANALYSIS FUNCTION

def analyze_resume(
    pdf_path,
    required_skills,
    required_education,
    required_experience,
    job_description
):

    candidate = parse_resume(pdf_path)

    resume_text = extract_text_from_pdf(pdf_path)

    vectors = calculate_tfidf([
        resume_text,
        job_description
    ])

    similarity = calculate_similarity(
        vectors[0],
        vectors[1]
    )

    results = calculate_scores(
        candidate,
        similarity,
        required_skills,
        required_education,
        required_experience
    )

    classification = classify_candidate(
        results["final_score"]
    )

    return {
        "candidate": candidate,
        "results": results,
        "classification": classification
    }
