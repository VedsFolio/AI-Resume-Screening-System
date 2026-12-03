
import math
from tfidf_processor import calculate_tf, calculate_idf

# Resume and job description
resume = "python developer sql machine learning pandas"

job_description = "python developer sql data analysis pandas"


# Calculate TF-IDF values
documents = [resume, job_description]

resume_tf = calculate_tf(resume)
job_tf = calculate_tf(job_description)

idf_values = calculate_idf(documents)


# Create TF-IDF vectors
words = set(resume_tf) | set(job_tf)

resume_vector = []
job_vector = []

for word in words:

    resume_vector.append(
        resume_tf.get(word, 0) * idf_values[word]
    )

    job_vector.append(
        job_tf.get(word, 0) * idf_values[word]
    )


# Calculate dot product
dot_product = sum(
    a * b for a, b in zip(resume_vector, job_vector)
)

# Calculate vector lengths
resume_length = math.sqrt(
    sum(a ** 2 for a in resume_vector)
)

job_length = math.sqrt(
    sum(b ** 2 for b in job_vector)
)


# Calculate cosine similarity
similarity = dot_product / (resume_length * job_length)

print("Resume:", resume)
print("Job Description:", job_description)

print("\nCosine Similarity:", round(similarity, 4))
print("Match Percentage:", round(similarity * 100, 2), "%")
