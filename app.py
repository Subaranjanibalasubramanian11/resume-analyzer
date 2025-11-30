from flask import Flask, render_template, request
import os
import pandas as pd
from werkzeug.utils import secure_filename
import json
from resumeanalysis import analyze_resume, extract_text_from_pdf, auto_detect_job_role

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Load nested job roles from JSON
with open('esco_job_roles.json', 'r', encoding='utf-8') as f:
    job_roles_data = json.load(f)

def get_job_data_by_subrole(subrole, job_roles_data):
    for category_data in job_roles_data.values():
        subroles = category_data.get("subroles", {})
        if subrole in subroles:
            return subroles[subrole]
    return None

@app.route('/', methods=['GET', 'POST'])
def index():
    results = []

    if request.method == 'POST':
        files = request.files.getlist('resumes')
        selected_role = request.form.get('job_role')

        for file in files:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            with open(filepath, 'rb') as f:
                resume_text = extract_text_from_pdf(f)

            # Auto-detect job role if requested
            job_role = auto_detect_job_role(resume_text, job_roles_data) if selected_role == 'auto' else selected_role

            # Get job data from grouped structure
            job_data = get_job_data_by_subrole(job_role, job_roles_data)

            with open(filepath, 'rb') as f:
                result = analyze_resume(f, job_role, job_data)  # Assuming you pass job_data to resumeanalysis

            results.append({
                'filename': filename,
                'job_role': job_role,
                'skills': ", ".join(result.get('skills', [])),
                'technical_achievements': ", ".join(result.get('technical_achievements', [])),
                'non_technical_achievements': ", ".join(result.get('non_technical_achievements', [])),
                'soft_skills': ", ".join(result.get('soft_skills', [])),
                'projects': ", ".join(result.get('projects', [])),
                'missing_sections': ", ".join(result.get('missing_sections', [])),
                'suggestions': result.get('suggestions', []),
                'grade': result.get('grade', ''),
                'feedback': result.get('feedback', '')
            })

        pd.DataFrame(results).to_csv('results.csv', index=False)

    return render_template('index.html', job_roles=job_roles_data, results=results)

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
