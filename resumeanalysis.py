import pdfplumber
import spacy
import re

nlp = spacy.load("en_core_web_sm")

def extract_text_from_pdf(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            content = page.extract_text()
            if content:
                text += content + "\n"
    return text

def auto_detect_job_role(text, job_roles_data):
    detected_role = "General"
    max_matches = 0

    for category, data in job_roles_data.items():
        for subrole, role_data in data.get("subroles", {}).items():
            skills = role_data.get("skills", [])
            matches = sum(text.lower().count(skill.lower()) for skill in skills)
            if matches > max_matches:
                detected_role = subrole
                max_matches = matches
    return detected_role

def analyze_resume(file, job_role, job_data):
    text = extract_text_from_pdf(file)
    doc = nlp(text)

    target_skills = job_data.get("skills", [])
    required_sections = job_data.get("sections", [])

    # Section check
    missing_sections = [s for s in required_sections if s.lower() not in text.lower()]

    # Skills extraction
    extracted_skills = [skill for skill in target_skills if skill.lower() in text.lower()]

    # Soft skills
    soft_keywords = ["communication", "leadership", "teamwork", "adaptability", "critical thinking"]
    soft_skills = [s for s in soft_keywords if s.lower() in text.lower()]

    # Achievements
    tech_achieve_keywords = ["hackathon", "certification", "coding", "technical", "award"]
    nontech_achieve_keywords = ["dance", "singing", "sports", "volunteering"]
    technical_achievements = [kw for kw in tech_achieve_keywords if kw.lower() in text.lower()]
    non_technical_achievements = [kw for kw in nontech_achieve_keywords if kw.lower() in text.lower()]

    # Project detection
    projects = []
    for line in text.split('\n'):
        if "project" in line.lower() or re.search(r'\bproject[:\s]', line.lower()):
            projects.append(line.strip())

    # Scoring logic
    skill_score = len(extracted_skills) / len(target_skills) * 40 if target_skills else 10
    section_score = (len(required_sections) - len(missing_sections)) / len(required_sections) * 30 if required_sections else 10
    soft_score = len(soft_skills) / len(soft_keywords) * 15
    achievement_score = (len(technical_achievements) + len(non_technical_achievements)) * 2
    grade = min(round(skill_score + section_score + soft_score + achievement_score, 2), 100)

    # Feedback generation
    if grade >= 80:
        feedback = "Excellent resume for the selected job role."
    elif grade >= 60:
        feedback = "Good resume. Try improving with more role-specific skills or achievements."
    else:
        feedback = "Resume needs improvement. Focus on missing skills, sections, and achievements."

    suggestions = []
    if missing_sections:
        suggestions.append(f"Add missing sections: {', '.join(missing_sections)}")
    if len(extracted_skills) < len(target_skills):
        missing_skills = [s for s in target_skills if s not in extracted_skills]
        suggestions.append(f"Include more technical skills like: {', '.join(missing_skills)}")
    if not soft_skills:
        suggestions.append("Highlight soft skills such as leadership, communication, or teamwork.")
    if not technical_achievements:
        suggestions.append("Mention technical achievements or awards if any.")
    if not projects:
        suggestions.append("Include at least one project you've worked on.")

    return {
        "skills": extracted_skills,
        "soft_skills": soft_skills,
        "technical_achievements": technical_achievements,
        "non_technical_achievements": non_technical_achievements,
        "projects": projects[:3],
        "missing_sections": missing_sections,
        "suggestions": suggestions,
        "grade": grade,
        "feedback": feedback
    }
