import os
import re
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from dotenv import load_dotenv
import pymupdf
from app.analyzer import analyze_resume, estimate_tokens

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("OPENAI_API_KEY")

app = FastAPI(
    title="AI Resume Analyzer API",
    description="API for analyzing resumes against job descriptions",
    version="1.0.0"
)

ALLOWED_EXTENSIONS = {".pdf", ".txt"}
MAX_FILE_SIZE = 5 * 1024 * 1024

@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "message": "Resume Analyzer API is running"
    }

def read_resume_file(file_name, file_bytes):

    extension = Path(file_name).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are allowed"
        )

    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 5 MB"
        )

    try:
        if extension == ".txt":
            resume_text = file_bytes.decode("utf-8")

        else:
            document = pymupdf.open(
                stream=file_bytes,
                filetype="pdf"
            )

            resume_text = "\n".join(
                page.get_text()
                for page in document
            )

            document.close()

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to read the uploaded resume"
        )

    if not resume_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Resume file contains no readable text"
        )

    return resume_text
@app.post("/analyze")
async def analyze(
    job_description: str = Form(...),
    resume_text: str = Form(None),
    resume_file: UploadFile = File(None)
):

    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty"
        )

    if resume_file is not None:

        file_bytes = await resume_file.read()

        resume_content = read_resume_file(
            resume_file.filename or "",
            file_bytes
        )

    elif resume_text and resume_text.strip():

        resume_content = resume_text

        if len(resume_content.encode("utf-8")) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Resume text must not exceed 5 MB"
            )

    else:
        raise HTTPException(
            status_code=400,
            detail="Please provide a resume file or resume text"
        )

    # Analyze resume
    result = analyze_resume(
        resume_content,
        job_description
    )

    # Estimate token usage
    input_tokens = estimate_tokens(
        resume_content + " " + job_description
    )

    output_tokens = estimate_tokens(
        str(result)
    )

    return {
        **result,
        "token_usage": {
            "input_tokens_estimated": input_tokens,
            "output_tokens_estimated": output_tokens,
            "total_tokens_estimated": input_tokens + output_tokens
        },
        "estimated_cost_usd": 0.0
    }
