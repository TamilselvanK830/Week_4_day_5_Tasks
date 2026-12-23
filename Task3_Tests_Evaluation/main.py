
import json
from fastapi import FastAPI, UploadFile, File, HTTPException
from app.analyzer import extract_skills

app = FastAPI(title="Resume Analyzer - Task 3")


# Mock LLM function (no API key required)
def llm_call(resume_text):
    skills = extract_skills(resume_text)
    return json.dumps({"skills": skills})


def analyze_resume(resume_text):
    for attempt in range(2):
        try:
            response = llm_call(resume_text)
            return json.loads(response)
        except json.JSONDecodeError:
            if attempt == 1:
                raise HTTPException(
                    status_code=500,
                    detail="Invalid LLM response"
                )


@app.post("/analyze")
async def analyze(resume_file: UploadFile = File(...)):

    if not resume_file.filename.lower().endswith(".txt"):
        raise HTTPException(
            status_code=400,
            detail="Only TXT files are supported"
        )

    content = await resume_file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Resume file is empty"
        )

    resume_text = content.decode("utf-8")

    result = analyze_resume(resume_text)

    return {
        "filename": resume_file.filename,
        "skills": result["skills"]
    }
