
import re

SKILLS = [
    "python",
    "fastapi",
    "sql",
    "machine learning",
    "django",
    "java",
    "javascript",
    "pandas",
    "numpy",
    "tensorflow",
    "pytorch"
]

SKILL_ALIASES = {
    "python": ["python", "python programming"],
    "fastapi": ["fastapi", "fast api"],
    "sql": ["sql", "structured query language"],
    "machine learning": ["machine learning", "ml"],
    "django": ["django"],
    "java": ["java"],
    "javascript": ["javascript", "js"],
    "pandas": ["pandas"],
    "numpy": ["numpy"],
    "tensorflow": ["tensorflow"],
    "pytorch": ["pytorch"]
}


def extract_skills(resume_text):

    found_skills = []

    text = resume_text.lower()

    for skill, aliases in SKILL_ALIASES.items():

        for alias in aliases:

            pattern = r"\b" + re.escape(alias) + r"\b"

            if re.search(pattern, text):
                found_skills.append(skill)
                break

    return found_skills


def calculate_metrics(expected, predicted):

    expected = set(expected)
    predicted = set(predicted)

    correct = expected.intersection(predicted)

    precision = len(correct) / len(predicted) if predicted else 0
    recall = len(correct) / len(expected) if expected else 0

    return precision, recall
