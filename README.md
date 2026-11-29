# ResumeMatch — AI-Powered Resume Intelligence & Optimization

**An end-to-end, human-in-the-loop AI application that analyzes resumes against job descriptions, evaluates qualifications using evidence-based matching, and generates user-approved resume improvements.**

Built with **LangGraph, LangChain, Groq LLMs, Python, FastAPI, Pydantic, React, TypeScript, Docker, and Railway**.

[**Live Application**](https://resumematch.up.railway.app/) · [**GitHub Repository**](https://github.com/preethamjaladi/resume_analyzer)

---

## Overview

ResumeMatch bridges the gap between traditional keyword-based resume screening and intelligent, explainable resume analysis.

Instead of relying solely on keyword overlap or asking an LLM to generate an arbitrary match percentage, ResumeMatch combines **LLM-powered information extraction, structured requirement matching, deterministic scoring, evidence verification, and human oversight**.

The result is an application that helps candidates understand how their experience aligns with a job, identify qualification gaps, and improve their resume without blindly accepting AI-generated changes.

### Key Highlights

- **LangGraph Workflow Orchestration:** Stateful, multi-stage AI pipelines with conditional routing and human-in-the-loop interrupts.
- **Structured LLM Outputs:** Schema-constrained resume parsing, JD extraction, requirement matching, and optimization using Pydantic.
- **Evidence-Based Evaluation:** Requirement-level assessments supported by resume evidence and verification logic.
- **Deterministic Match Scoring:** Transparent Python-based scoring, separating LLM interpretation from numerical evaluation.
- **Human-in-the-Loop Optimization:** Review classifications, correct assessments, and approve individual resume edits.
- **Full-Stack Architecture:** React/TypeScript frontend connected to a FastAPI REST backend.
- **Security-Conscious Design:** Anonymous session tokens, expiration-based cleanup, input validation, and API abuse controls.
- **Cloud Deployment:** Containerized frontend and backend deployed on Railway with Nginx reverse proxying.

## Features

### 1. Intelligent Resume & Job Description Parsing

Uses LLMs to extract normalized information from unstructured resume and job-description text.

**Resume extraction:** Professional summary, skills, employment history, projects, education, certifications, and related details.

**Job-description extraction:** Responsibilities, technical skills, education, experience, certifications, required qualifications, and preferred qualifications.

Pydantic schemas provide predictable structured outputs for downstream processing.

### 2. Requirement-Level Resume Matching

Evaluates each extracted job requirement against the candidate's experience.

Each assessment includes:

- Requirement ID and classification.
- Match status: `met`, `partially_met`, `not_met`, or `unknown`.
- Supporting resume evidence when available.
- Match type and explanation.

The matching logic distinguishes direct evidence from related experience and insufficient information.

### 3. Evidence Verification & Deterministic Scoring

A dedicated verification stage applies rule-based checks to evidence, skills, education, and experience.

Final match scores are calculated using deterministic Python logic rather than asking the LLM to invent a percentage.

Required qualifications receive greater weight than preferred qualifications, and unmet mandatory requirements are reported as hard gaps.

This separation improves consistency, auditability, and explainability.

### 4. Human-in-the-Loop Review

ResumeMatch uses LangGraph checkpoints and interrupts to pause the workflow for user decisions.

Users can:

- Review individual requirement assessments.
- Approve or correct AI classifications.
- Provide additional context.
- Request tailored resume improvements.

The workflow resumes using the reviewed information and recalculates the match score.

### 5. AI-Assisted Resume Optimization

Generates job-specific improvement suggestions based on the original resume, extracted requirements, and human-reviewed analysis.

Suggestions emphasize clarity, relevance, and factual accuracy rather than fabricated qualifications or exaggerated achievements.

### 6. Controlled Resume Editing

ResumeMatch converts eligible suggestions into structured edit proposals.

Users can **accept, reject, or manually edit** proposed replacements.

A deterministic patching system validates source-text positions, detects overlapping changes, and applies approved replacements while preserving unchanged resume content.

The resulting resume can be previewed and exported as a TXT file.

### 7. Anonymous Sessions & API Protection

The application does not require account registration.

Implemented safeguards include:

- Cryptographically generated session tokens.
- SHA-256 token hashing and constant-time comparison.
- Session isolation and 15-minute expiration.
- Temporary in-memory LangGraph checkpoints with cleanup.
- Request validation and document-size limits.
- Process-local analysis rate limiting and concurrency controls.
- Separation of trusted LLM instructions from untrusted document content.
- Groq API error handling.
- Nginx security headers and no-store API responses.

**Storage model:** Session and workflow data are temporary and held in application memory, not a permanent application database. Third-party AI provider data handling is separate.

## Technology Stack

| Layer                            | Technologies                                                               |
| -------------------------------- | -------------------------------------------------------------------------- |
| **AI & LLM Engineering**         | Groq API, GPT-OSS 20B, LangChain, LangGraph                                |
| **AI Workflow**                  | StateGraph, Conditional Routing, Interrupts, Checkpointing                 |
| **Structured Data & Validation** | Pydantic v2, JSON Schema, Python Type Hints                                |
| **Backend**                      | Python 3.12, FastAPI, REST APIs, Uvicorn                                   |
| **Frontend**                     | React, TypeScript, Vite, Tailwind CSS, Lucide React                        |
| **Testing**                      | Pytest, FastAPI TestClient, Mocked LLM Testing                             |
| **Security**                     | Session Tokens, Request Validation, Rate Limiting, Prompt Trust Boundaries |
| **Infrastructure**               | Docker, Docker Compose, Nginx, Railway, Git, GitHub                        |

## System Architecture

```mermaid
flowchart TD
    A[React + TypeScript Frontend] --> B[Nginx Reverse Proxy]
    B --> C[FastAPI REST API]
    C --> D[Anonymous Session Management]
    D --> E[LangGraph Workflow]

    E --> F[Resume Extraction]
    E --> G[Job Description Extraction]

    F --> H[Requirement Comparison]
    G --> H

    H --> I[Evidence Verification]
    I --> J[Deterministic Scoring]
    J --> K[Human Review Checkpoint]

    K --> L{Optimize Resume?}
    L -->|No| M[Final Analysis]
    L -->|Yes| N[AI Suggestions]
    N --> O[Structured Edit Proposals]
    O --> P[User Edit Approval]
    P --> Q[Deterministic Resume Patching]
    Q --> R[Tailored Resume]
```

### Design Decisions

**Probabilistic AI + Deterministic Logic:** LLMs interpret unstructured language, while Python handles scoring and edit application.

**Structured Contracts:** Pydantic models validate the shape of LLM responses and enforce consistent data contracts.

**Human Oversight:** LangGraph interrupts allow users to review important decisions before continuing the workflow.

**Evidence-First Matching:** Matching decisions include source evidence and verification checks, rather than depending entirely on semantic similarity.

**Modular Architecture:** Extraction, comparison, verification, scoring, optimization, and patching are implemented as separate components.

## Getting Started

### Prerequisites

- Python 3.12+
- Node.js and npm
- Git
- A Groq API key
- Docker and Docker Compose (optional)

### Option A — Run with Docker (Recommended)

**1. Clone the repository**

```bash
git clone https://github.com/preethamjaladi/resume_analyzer.git
cd resume_analyzer
```

**2. Configure environment variables**

Create a `.env` file in the repository root:

```env
GROQ_API_KEY=your_groq_api_key
```

**3. Build and start**

```bash
docker compose up -d --build
```

**4. Open ResumeMatch**

```text
http://localhost:8080
```

To stop the application:

```bash
docker compose down
```

### Option B — Run Backend and Frontend Separately

**Backend**

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate

pip install -r resume_analyzer/requirements.txt

python -m uvicorn resume_analyzer.api:app --reload
```

The backend runs at `http://localhost:8000`.

**Frontend**

In another terminal:

```bash
cd resume-analyzer-frontend

npm ci
npm run dev
```

Open `http://localhost:5173`.

Vite proxies `/api` requests to the locally running FastAPI server.

## REST API

| Method | Endpoint                       | Purpose                                       |
| ------ | ------------------------------ | --------------------------------------------- |
| GET    | `/health`                      | Application health check                      |
| POST   | `/analyses`                    | Start resume/JD analysis and create a session |
| POST   | `/analyses/{thread_id}/review` | Submit human-review decisions                 |
| POST   | `/analyses/{thread_id}/edits`  | Submit approved resume edits                  |

The initial analysis returns a temporary session token. Subsequent review and edit requests require the `X-Analysis-Token` header.

When using the deployed frontend, API requests are routed through the `/api` prefix.

## Testing

ResumeMatch includes automated tests covering input validation, session security, rate limiting, API behavior, human review, scoring, resume editing, and prompt trust boundaries.

Run the full test suite:

```bash
python -m pytest resume_analyzer/tests/ -v
```

Run specific security tests:

```bash
python -m pytest resume_analyzer/tests/test_prompt_security.py -v
python -m pytest resume_analyzer/tests/test_adversarial_security.py -v
```

Most automated tests use mocked LLM interfaces to avoid unnecessary API calls and improve reproducibility.

Mock-based adversarial tests validate message-role separation; they do not guarantee resistance to every prompt-injection attack.

## Deployment

ResumeMatch is deployed on **Railway** using separate containerized services.

- **Frontend:** React application served through Nginx.
- **Backend:** FastAPI application running the LangGraph workflow.
- **Networking:** Nginx forwards API requests to the backend using Railway private networking.
- **Secrets:** Groq credentials are configured as backend environment variables.
- **Builds:** Dockerfiles provide reproducible container-based deployment steps.

Live application: [**https://resumematch.up.railway.app/**](https://resumematch.up.railway.app/)

## Engineering Focus

This project demonstrates practical experience in:

**Generative AI Engineering:** LLM integration, prompt design, structured outputs, stateful AI workflows, and human-in-the-loop systems.

**Backend Engineering:** REST APIs, request validation, modular service design, session management, and error handling.

**Full-Stack Development:** React, TypeScript, API integration, interactive workflows, and responsive application design.

**Software Reliability:** Deterministic business logic, automated testing, secure API boundaries, and containerized deployment.

**AI Safety & Reliability:** Evidence-supported generation, prompt trust separation, user approval, and controls against unsupported resume claims.

---

**Built by [Preetham Jaladi](https://github.com/preethamjaladi)**

*Making resume matching more transparent, explainable, and user-controlled.*
