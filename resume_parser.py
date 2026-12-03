import re
from pypdf import PdfReader

# ----------------------------------
# 1. EXTRACT TEXT FROM PDF
# ----------------------------------

def extract_text_from_pdf(pdf_path):

    reader = PdfReader(pdf_path)

    extracted_text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            extracted_text += page_text + "\n"

    return extracted_text

# ----------------------------------
# 2. EXTRACT EMAIL
# ----------------------------------

def extract_email(text):

    email_pattern = r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'

    emails = re.findall(email_pattern, text)

    return emails[0] if emails else "Not Found"

# ----------------------------------
# 3. EXTRACT PHONE NUMBER
# ----------------------------------

def extract_phone(text):

    phone_pattern = r'(?<!\d)(?:\+91[-\s]?)?[6-9]\d{9}(?!\d)'

    phones = re.findall(phone_pattern, text)

    return phones[0] if phones else "Not Found"

# ----------------------------------
# 4. IDENTIFY SKILLS
# ----------------------------------

def extract_skills(text):

    skills_list = [
        "Python", "Java", "C", "C++", "JavaScript",
        "HTML", "CSS", "SQL", "MySQL", "MongoDB",
        "React", "Angular", "Node.js", "Flask", "Django",
        "Machine Learning", "Deep Learning", "NLP",
        "Data Science", "Pandas", "NumPy",
        "Scikit-learn", "Power BI", "Excel",
        "Git", "GitHub", "AWS", "Data Analysis"
    ]

    found_skills = []

    for skill in skills_list:

        pattern = r'(?<!\w)' + re.escape(skill) + r'(?!\w)'

        if re.search(pattern, text, re.IGNORECASE):
            found_skills.append(skill)

    return found_skills

# ----------------------------------
# 5. IDENTIFY EDUCATION
# ----------------------------------

def extract_education(text):

    education_keywords = [
        "B.Tech", "B.E.", "Bachelor of Technology",
        "Bachelor of Engineering",
        "B.Sc", "BCA", "BBA",
        "M.Tech", "M.E.", "M.Sc", "MCA", "MBA",
        "PhD", "Diploma", "HSC", "SSC",
        "Bachelor's", "Master's"
    ]

    found_education = []

    for qualification in education_keywords:

        pattern = re.escape(qualification)

        if re.search(pattern, text, re.IGNORECASE):
            found_education.append(qualification)

    return list(set(found_education))

# ----------------------------------
# 6. IDENTIFY EXPERIENCE
# ----------------------------------

def extract_experience(text):

    experience_pattern = (
        r'(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)'
    )

    experiences = re.findall(
        experience_pattern,
        text,
        re.IGNORECASE
    )

    if experiences:
        return experiences[0] + " years"

    if re.search(r'\bfresher\b|\bentry[- ]level\b', text, re.IGNORECASE):
        return "Fresher"

    return "Not Found"

# ----------------------------------
# 7. IDENTIFY CANDIDATE NAME
# ----------------------------------

def extract_name(text):

    lines = text.strip().split("\n")

    for line in lines:

        line = line.strip()

        if not line:
            continue

        if "@" in line:
            continue

        if re.search(r'\d', line):
            continue

        if len(line.split()) <= 4 and len(line) <= 50:
            return line

    return "Not Found"

# ----------------------------------
# 8. COMPLETE RESUME ANALYSIS
# ----------------------------------

def parse_resume(pdf_path):

    text = extract_text_from_pdf(pdf_path)

    if not text.strip():
        raise ValueError(
            "No text found. This may be a scanned PDF."
        )

    candidate_data = {

        "name": extract_name(text),

        "email": extract_email(text),

        "phone": extract_phone(text),

        "skills": extract_skills(text),

        "education": extract_education(text),

        "experience": extract_experience(text)

    }

    return candidate_data