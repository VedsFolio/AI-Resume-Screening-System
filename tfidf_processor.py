
import math
from collections import Counter

# Sample resume and job description
resume = "python developer sql machine learning pandas"

job_description = "python developer sql data analysis pandas"


def calculate_tf(text):

    words = text.split()
    word_count = Counter(words)

    total_words = len(words)

    tf = {}

    for word, count in word_count.items():
        tf[word] = count / total_words

    return tf


def calculate_idf(documents):

    total_documents = len(documents)

    all_words = set()

    for document in documents:
        all_words.update(document.split())

    idf = {}

    for word in all_words:

        count = sum(
            1 for document in documents
            if word in document.split()
        )

        idf[word] = math.log(
            (1 + total_documents) / (1 + count)
        ) + 1

    return idf


# Calculate TF
resume_tf = calculate_tf(resume)
job_tf = calculate_tf(job_description)

# Calculate IDF
documents = [resume, job_description]
idf_values = calculate_idf(documents)

# Calculate TF-IDF
print("Resume TF-IDF:")

for word, tf_value in resume_tf.items():
    print(word, ":", round(tf_value * idf_values[word], 4))

print("\nJob Description TF-IDF:")

for word, tf_value in job_tf.items():
    print(word, ":", round(tf_value * idf_values[word], 4))
