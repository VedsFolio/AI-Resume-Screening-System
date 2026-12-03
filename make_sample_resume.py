
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

pdf_path = "sample_resumes/sample_resume.pdf"

document = SimpleDocTemplate(pdf_path, pagesize=A4)

styles = getSampleStyleSheet()

content = []

resume_data = [
    ("Title", "RAHUL SHARMA"),
    ("Normal", "Email: rahul.sharma@gmail.com"),
    ("Normal", "Phone: 9876543210"),
    ("Heading2", "CAREER OBJECTIVE"),
    ("Normal", "Looking for a Python Developer opportunity."),
    ("Heading2", "EDUCATION"),
    ("Normal", "B.Tech in Computer Science"),
    ("Normal", "Diploma in Computer Engineering"),
    ("Heading2", "TECHNICAL SKILLS"),
    ("Normal", "Python, Java, SQL, HTML, CSS, JavaScript"),
    ("Normal", "Machine Learning, Pandas, NumPy, Git"),
    ("Heading2", "EXPERIENCE"),
    ("Normal", "1 year of experience in Python development."),
    ("Heading2", "PROJECTS"),
    ("Normal", "Student Management System using Python and MySQL.")
]

for style, text in resume_data:
    content.append(Paragraph(text, styles[style]))
    content.append(Spacer(1, 10))

document.build(content)

print("Sample resume PDF created successfully!")
print("Location:", pdf_path)
