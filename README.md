# AI Resume Screening System

## Project Overview

The AI Resume Screening System is a Python-based application designed to automate the initial process of resume analysis and candidate evaluation.

The application extracts important information from PDF resumes, processes the extracted text, compares candidate profiles with job requirements, and calculates suitability scores. It provides candidate classifications, rankings, and downloadable analysis reports through an interactive web interface.

## Key Features

- Upload multiple PDF resumes.
- Extract candidate information such as name, email, phone number, skills, education, and experience.
- Process resume text using basic Natural Language Processing techniques.
- Identify relevant skills using keyword matching.
- Calculate text similarity using TF-IDF and cosine similarity.
- Evaluate candidates using a weighted scoring method.
- Classify candidates based on suitability scores.
- Rank candidates according to their final scores.
- Generate downloadable PDF and CSV reports.
- Interactive web interface developed using Streamlit.

## Technologies Used

- **Programming Language:** Python
- **Web Framework:** Streamlit
- **Data Processing:** Pandas
- **PDF Processing:** PyPDF
- **Text Processing:** Regular Expressions and Python built-in modules
- **Text Analysis:** TF-IDF and Cosine Similarity
- **PDF Report Generation:** ReportLab
- **Report Export:** PDF and CSV

## Project Structure

```text
AI-Resume-Screening-System/
│
├── .streamlit/
│   └── config.toml
│
├── app.py
├── resume_parser.py
├── nlp_processor.py
├── tfidf_processor.py
├── similarity_calculator.py
├── candidate_scorer.py
├── candidate_ranking.py
├── screening_engine.py
├── report_generator.py
├── make_sample_resume.py
├── test_parser.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Execution

### 1. Clone the Repository

```bash
git clone https://github.com/VedsFolio/AI-Resume-Screening-System.git
```

### 2. Open the Project Folder

```bash
cd AI-Resume-Screening-System
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
python -m streamlit run app.py
```

The application will open in your default web browser.

## Candidate Evaluation Method

The system calculates the final suitability score using the following weighted criteria:

- Skills Matching: 40%
- Education: 20%
- Experience: 20%
- Resume Similarity: 20%

Candidates are classified into three categories:

- Highly Suitable: 80% or above
- Moderately Suitable: 60% to below 80%
- Less Suitable: Below 60%

## Limitations

- The current application is designed to process PDF resumes.
- Skill identification depends on predefined keywords.
- Similarity scores do not represent a complete understanding of candidate experience.
- The generated evaluation is intended for preliminary screening and should support, not replace, human recruitment decisions.

## Future Enhancements

- Support for additional resume formats.
- Advanced NLP and machine learning-based classification.
- Improved skill recognition.
- Database integration.
- Advanced candidate analytics.
- Cloud deployment.

## Project Purpose

This project demonstrates the practical application of Python, Natural Language Processing, text similarity techniques, and automated candidate evaluation in the recruitment process.

## GitHub Repository

[AI Resume Screening System – GitHub](https://github.com/VedsFolio/AI-Resume-Screening-System)