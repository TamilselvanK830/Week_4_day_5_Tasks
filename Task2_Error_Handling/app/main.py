
import os
import re
import uuid
import json
import time
import asyncio
import logging

from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from dotenv import load_dotenv
import pymupdf

from app.analyzer import analyze_resume, estimate_tokens


# Load environment variables
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("OPENAI_API_KEY")


# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# Create FastAPI application
app = FastAPI(
    title="AI Resume Analyzer API",
    description="Resume Analyzer with Error Handling and Timeouts",
    version="2.0.0"
)


# Configuration
ALLOWED_EXTENSIONS = {".pdf", ".txt"}
MAX_FILE_SIZE = 5 * 1024 * 1024
MAX_RESUME_TOKENS = 1000
LLM_TIMEOUT = 2
MAX_RETRIES = 2


# Request ID middleware
@app.middleware("http")
async def add_request_id(request: Request, call_next):

    request_id = str(uuid.uuid4())

    request.state.request_id = request_id

    logger.info(f"Request started: {request_id}")

    response = await call_next(request)

    response.headers["X-Request-ID"] = request_id

    logger.info(f"Request completed: {request_id}")

    return response


# Health endpoint
@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "message": "Resume Analyzer API is running"
    }


# Read resume file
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
                page.get_text() for page in document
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


# Simulated LLM call for testing
async def mock_llm_call(resume_text, job_description):

    if "[TEST_TIMEOUT]" in job_description:
        await asyncio.sleep(5)

    if "[TEST_RATE_LIMIT]" in job_description:
        raise RuntimeError("RATE_LIMIT")

    if "[TEST_INVALID_JSON]" in job_description:
        return "{invalid json"

    if "[TEST_SERVICE_ERROR]" in job_description:
        raise RuntimeError("SERVICE_ERROR")

    return json.dumps(
        analyze_resume(resume_text, job_description)
    )


# LLM call with timeout and retry
async def analyze_with_retry(resume_text, job_description):

    for attempt in range(1, MAX_RETRIES + 1):

        try:

            response = await asyncio.wait_for(
                mock_llm_call(resume_text, job_description),
                timeout=LLM_TIMEOUT
            )

            result = json.loads(response)

            return result

        except asyncio.TimeoutError:

            logger.warning(f"LLM timeout: attempt {attempt}")

            if attempt == MAX_RETRIES:
                raise HTTPException(
                    status_code=503,
                    detail="Service temporarily unavailable. Please try again."
                )

        except json.JSONDecodeError:

            logger.warning(f"Invalid JSON: attempt {attempt}")

            if attempt == MAX_RETRIES:
                raise HTTPException(
                    status_code=502,
                    detail="Unable to process LLM response."
                )

        except RuntimeError as error:

            logger.warning(f"LLM error: {error}, attempt {attempt}")

            if str(error) == "RATE_LIMIT":
                if attempt == MAX_RETRIES:
                    raise HTTPException(
                        status_code=503,
                        detail="Too many requests. Please try again later."
                    )

            else:
                if attempt == MAX_RETRIES:
                    raise HTTPException(
                        status_code=502,
                        detail="Resume analysis failed. Please try again."
                    )

        await asyncio.sleep(0.5)

    raise HTTPException(
        status_code=502,
        detail="Resume analysis failed."
    )


# Analyze endpoint
@app.post("/analyze")
async def analyze(
    request: Request,
    job_description: str = Form(...),
    resume_text: str = Form(None),
    resume_file: UploadFile = File(None)
):

    request_id = request.state.request_id

    logger.info(f"Analyzing resume: {request_id}")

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

    # Check resume token limit
    resume_tokens = estimate_tokens(resume_content)

    if resume_tokens > MAX_RESUME_TOKENS:
        raise HTTPException(
            status_code=413,
            detail="Resume exceeds the allowed token limit."
        )

    # Analyze resume with timeout and retry
    result = await analyze_with_retry(
        resume_content,
        job_description
    )

    # Estimate token usage
    input_tokens = estimate_tokens(
        resume_content + " " + job_description
    )

    output_tokens = estimate_tokens(str(result))

    logger.info(f"Analysis successful: {request_id}")

    return {
        **result,
        "request_id": request_id,
        "token_usage": {
            "input_tokens_estimated": input_tokens,
            "output_tokens_estimated": output_tokens,
            "total_tokens_estimated": input_tokens + output_tokens
        },
        "estimated_cost_usd": 0.0
    }
