
import re

def clean_text(text):

    # Convert text into lowercase
    text = text.lower()

    # Remove special characters and punctuation
    text = re.sub(r'[^a-z0-9\s]', '', text)

    # Remove extra spaces
    text = re.sub(r'\s+', ' ', text)

    return text.strip()


# Testing the function
sample_text = """
I am a Python Developer with 1 year of experience.
I have worked with Python, SQL and Machine Learning.
"""

cleaned_text = clean_text(sample_text)

print("Original Text:")
print(sample_text)

print("\nCleaned Text:")
print(cleaned_text)


# List of common stop words
stop_words = [
    "i", "am", "is", "are", "the", "a", "an",
    "and", "with", "have", "has", "of", "in",
    "to", "for", "my", "me", "our", "we"
]


def remove_stop_words(text):

    words = text.split()

    filtered_words = []

    for word in words:
        if word not in stop_words:
            filtered_words.append(word)

    return " ".join(filtered_words)

final_text = remove_stop_words(cleaned_text)

print("\nAfter Stop Word Removal:")
print(final_text)


# List of technical skills
technical_skills = [
    "python", "java", "c++", "javascript",
    "html", "css", "sql", "mysql", "mongodb",
    "react", "angular", "node.js", "flask",
    "django", "machine learning", "deep learning",
    "nlp", "data science", "pandas", "numpy",
    "scikit-learn", "power bi", "excel",
    "git", "github", "aws"
]


def identify_skills(text):

    found_skills = []

    for skill in technical_skills:
        if skill in text:
            found_skills.append(skill)

    return found_skills


skills = identify_skills(final_text)

print("\nIdentified Technical Skills:")
print(skills)