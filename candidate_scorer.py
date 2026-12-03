
def calculate_candidate_score(
    skills_score,
    education_score,
    experience_score,
    similarity_score
):

    # Assign weights
    skills_weight = 0.40
    education_weight = 0.20
    experience_weight = 0.20
    similarity_weight = 0.20

    # Calculate weighted score
    total_score = (
        skills_score * skills_weight +
        education_score * education_weight +
        experience_score * experience_weight +
        similarity_score * similarity_weight
    )

    return round(total_score, 2)


# Sample candidate scores
skills = 80
education = 90
experience = 60
similarity = 50.31

# Calculate final score
final_score = calculate_candidate_score(
    skills,
    education,
    experience,
    similarity
)

print("========== CANDIDATE ANALYSIS ==========")
print("Skills Score:", skills)
print("Education Score:", education)
print("Experience Score:", experience)
print("Similarity Score:", similarity)

print("----------------------------------------")
print("Final Suitability Score:", final_score, "%")
print("========================================")


def classify_candidate(score):

    if score >= 80:
        return "Highly Suitable"

    elif score >= 60:
        return "Moderately Suitable"

    else:
        return "Less Suitable"

classification = classify_candidate(final_score)

print("Candidate Classification:", classification)