import re
def extract_resume_data(resume_text):

    name_match = re.search(
        r"Name:\s*(.*?)(?=\s+Experience:|\s+Skills:|$)",
        resume_text,
        re.IGNORECASE
    )

    candidate_name = (
        name_match.group(1).strip()
        if name_match else "Unknown"
    )

    skills_match = re.search(
        r"Skills:\s*(.*?)(?=\s+Education:|\s+Projects:|$)",
        resume_text,
        re.IGNORECASE
    )

    if skills_match:
        skills = [
            skill.strip()
            for skill in skills_match.group(1).split(",")
            if skill.strip()
        ]
    else:
        skills = []

    return {
        "candidate_name": candidate_name,
        "skills": skills
    }

def analyze_resume(resume_text, job_description):

    resume_data = extract_resume_data(resume_text)

    resume_skills = [
        skill.lower() for skill in resume_data["skills"]
    ]
    available_skills = [
        "python",
        "fastapi",
        "sql",
        "machine learning",
        "rest api",
        "django",
        "java",
        "javascript",
        "html",
        "css",
        "pandas",
        "numpy",
        "tensorflow",
        "pytorch",
        "data analysis",
        "deep learning"
    ]
    job_skills = []

    for skill in available_skills:

        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, job_description, re.IGNORECASE):
            job_skills.append(skill)

    matched_skills = []
    missing_skills = []

    for skill in job_skills:

        if skill in resume_skills:
            matched_skills.append(skill)
        else:
            missing_skills.append(skill)
    if job_skills:
        score = round(
            len(matched_skills) / len(job_skills) * 100
        )
    else:
        score = 0

    reasoning = (
        f"{len(matched_skills)} out of "
        f"{len(job_skills)} job skills matched."
    )

    return {
        "candidate_name": resume_data["candidate_name"],
        "score": score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "reasoning": reasoning
    }
def estimate_tokens(text):

    return len(text.split())