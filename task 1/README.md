# GreenLight AI

GreenLight AI is an AI Opportunity Decision Assistant for Foras Khadra. It helps a user decide whether a scholarship, internship, grant, training program, or youth opportunity is suitable, urgent, and worth applying to.

## Problem Statement

Opportunity platforms help young people discover programs, but users still need to judge fit, eligibility, deadlines, missing documents, and trust signals. GreenLight AI adds a decision layer on top of opportunities so users can move from “I found something” to “I know what to do next.”

## Why It Fits Foras Khadra

Foras Khadra publishes hundreds of opportunities for young people. A lightweight AI decision assistant can reduce confusion, highlight missing requirements, flag things to verify, and help users prioritize the opportunities that deserve their time.

## Features

- Select one of four realistic mock opportunities or paste custom opportunity text.
- Fill a user profile with country, age, education, interests, skills, language level, documents, travel ability, and funding needs.
- Receive a structured decision report with Apply, Maybe Apply, or Not Recommended.
- See fit score, confidence, deadline urgency, risk level, eligibility analysis, red flags, checklist, and action plan.
- Real AI mode through the FastAPI backend.
- Demo fallback mode when no API key is configured.
- Responsive React UI with polished result cards and visual decision badges.

## Tech Stack

- Frontend: React, Vite, lucide-react, CSS
- Backend: FastAPI, Pydantic, pydantic-settings
- AI Provider: OpenAI Responses API
- Default model: `gpt-5.5`
- Validation: Pydantic request and response models

## How The AI Analysis Works

The frontend sends opportunity text or a sample opportunity ID plus the user profile to the backend. The backend builds a structured prompt and asks OpenAI for JSON matching the `AnalysisReport` schema. The response is validated with Pydantic before returning to the UI.

If the API key is missing, the API fails, or the AI response is invalid, the backend returns a deterministic fallback report using eligibility, document, deadline, funding, and red-flag heuristics.

## Run The Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

The backend will be available at `http://localhost:8000`.

## Run The Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

The frontend will be available at `http://localhost:5173`.

## Environment Variables

Backend variables in `backend/.env`:

```bash
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-5.5
AI_TIMEOUT_SECONDS=25
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

Frontend variables in `frontend/.env`:

```bash
VITE_API_URL=http://localhost:8000
```

## Demo Mode

If `OPENAI_API_KEY` is empty, the app still runs. The backend uses `backend/app/fallback.py` to generate a realistic structured report. Demo mode is useful for local review, screenshots, and GitHub evaluation without exposing a secret.

## API Endpoints

`GET /api/health`

Returns API status and whether AI mode is enabled.

`GET /api/opportunities`

Returns the mock opportunity list.

`GET /api/opportunities/{opportunity_id}`

Returns one mock opportunity.

`POST /api/analyze`

Analyzes a selected or pasted opportunity against the user profile.

## Example Request

```json
{
  "opportunity_id": "green-futures-scholarship",
  "profile": {
    "country_region": "Palestine",
    "age": 22,
    "education_level": "Undergraduate student",
    "field_of_interest": "renewable energy and data",
    "skills": ["Python", "research", "communication"],
    "language_level": "Intermediate English",
    "available_documents": ["CV", "transcript", "passport"],
    "can_travel": true,
    "needs_funding": true,
    "timeline_availability": "I can prepare documents this week.",
    "notes": "Interested in climate programs."
  }
}
```

## Example Response

```json
{
  "decision": "Apply",
  "fit_score": 82,
  "confidence": 84,
  "urgency": "Medium",
  "risk_level": "Low",
  "opportunity_summary": "Green Futures Undergraduate Scholarship 2026 by European Climate Education Fund...",
  "eligibility_analysis": "The current profile receives a fit score based on visible eligibility clues...",
  "fit_reasons": ["The opportunity appears open to international or regional applicants."],
  "concerns": ["No major profile mismatch was detected from the available text."],
  "missing_requirements": ["Check whether an English certificate or proof is required."],
  "application_checklist": ["Open the official opportunity page and verify details."],
  "deadline_analysis": "The deadline is 2026-08-15...",
  "potential_red_flags": ["No obvious red flags were detected, but official source verification is still required."],
  "action_plan": ["Block focused time to complete the application package."],
  "suggested_next_steps": ["Open the official application portal and create a document checklist."],
  "score_breakdown": [
    {
      "label": "Location fit",
      "impact": "positive",
      "detail": "The opportunity uses broad or regional eligibility language."
    }
  ],
  "responsible_ai_note": "This report is decision support, not legal, immigration, financial, or safety advice...",
  "analysis_notes": "No AI API key was configured, so a deterministic demo analysis was used.",
  "analysis_mode": "demo-fallback"
}
```

## Project Structure

```text
.
├── backend
│   ├── app
│   │   ├── ai_service.py
│   │   ├── config.py
│   │   ├── fallback.py
│   │   ├── main.py
│   │   ├── models.py
│   │   └── sample_data.py
│   ├── .env.example
│   └── requirements.txt
├── frontend
│   ├── src
│   │   ├── api
│   │   │   └── client.js
│   │   ├── assets
│   │   │   └── greenlight-ai-hero.png
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── styles.css
│   ├── .env.example
│   ├── index.html
│   └── package.json
└── README.md
```

## Future Improvements

- Add real Foras Khadra opportunity ingestion.
- Store user profiles and previous analyses.
- Add multilingual Arabic and English UI.
- Add source URL extraction and official-domain verification hints.
- Add embeddings-based opportunity matching before decision analysis.
- Add tests for fallback heuristics and API contracts.

## Responsible AI Notes

GreenLight AI is a decision-support tool. It should not be treated as legal, immigration, financial, or safety advice. The app intentionally uses careful wording for potential red flags and asks users to verify official sources before applying, paying fees, or sharing sensitive documents.
