
# AI Resume Analyzer

## 1. Purpose

The AI Resume Analyzer is a FastAPI application that compares a candidate's resume with a job description.

It extracts candidate information, identifies matched and missing skills, calculates a matching score, and provides a short explanation.

## 2. Architecture

```text
Task1_Analyzer_API/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   └── analyzer.py
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

### How it works

1. The user submits a resume and job description.
2. FastAPI receives the request.
3. The analyzer extracts candidate information and skills.
4. It compares resume skills with job requirements.
5. It calculates a matching score.
6. The API returns structured JSON results.

## 3. Setup

Install Python and create a virtual environment.

```powershell
py -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```powershell
py -m pip install -r requirements.txt
```

## 4. Environment Configuration

Create a `.env` file using `.env.example`.

Example:

```text
OPENAI_API_KEY=
```

The current analyzer uses local keyword-based matching and does not require an API key.

Never upload real API keys or secrets to GitHub.

## 5. Run the Application

From the project folder, run:

```powershell
py -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open the API documentation:

http://127.0.0.1:8000/docs

Health endpoint:

http://127.0.0.1:8000/health

## 6. Example API Request

Endpoint:

`POST /analyze`

Example using curl:

```bash
curl -X POST "http://127.0.0.1:8000/analyze" \
  -F "job_description=Python developer with Python, FastAPI, SQL, machine learning and REST API skills" \
  -F "resume_text=Name: Arun Kumar. Skills: Python, FastAPI, SQL, Machine Learning"
```

## 7. Example Structured Output

```json
{
  "candidate_name": "Arun Kumar",
  "score": 80,
  "matched_skills": [
    "python",
    "fastapi",
    "sql",
    "machine learning"
  ],
  "missing_skills": [
    "rest api"
  ],
  "reasoning": "4 out of 5 job skills matched.",
  "token_usage": {
    "input_tokens_estimated": 60,
    "output_tokens_estimated": 22,
    "total_tokens_estimated": 82
  },
  "estimated_cost_usd": 0
}
```

## 8. Limitations

- Keyword matching may miss skills expressed using different words.
- The score measures keyword overlap, not actual job performance.
- Resume formatting can affect text extraction.
- The system does not understand every skill in its full context.
- Token counts are estimates.

## 9. Fairness Note

This tool should support human decision-making, not replace it.

- Do not use protected personal characteristics to rank candidates.
- Evaluate candidates using job-related criteria.
- Test the system with diverse resume examples.
- Allow human review of every result.
- Do not reject a candidate based only on the generated score.

## 10. Can It Be Wrong?

Yes. The analyzer can miss skills, incorrectly match keywords, or misunderstand resume content. Human review is necessary before making hiring decisions.

## 11. How Do You Stop Bias?

Use job-related skills only, avoid protected personal information, test with diverse resumes, monitor results, and keep a human involved in final decisions.
