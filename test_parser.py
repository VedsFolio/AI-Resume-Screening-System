import os
from resume_parser import parse_resume

pdf_path = "sample_resumes/sample_resume.pdf"

if os.path.exists(pdf_path):

    result = parse_resume(pdf_path)

    print("\n========== CANDIDATE DETAILS ==========")

    for key, value in result.items():
        print(key.capitalize(), ":", value)

    print("=======================================")

else:
    print("Error: Resume PDF not found!")
    print("Please check the sample_resumes folder.")