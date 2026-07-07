# AI Dental Clinical Note Generator - Foundation

An enterprise-ready, production-inspired backend service designed to process dentist-patient audio transcripts into structured SOAP (Subjective, Objective, Assessment, Plan) clinical notes. 

This foundation establishes the Clean Architecture, DevOps tooling, logging, configuration, and testing setups required for a secure and scalable deployment (e.g., to AWS ECS or EKS).

---

## Folder Structure

```text
ai_scriber/
├── app/
│   ├── api/
│   │   └── routes.py              # API endpoint declarations (FastAPI routers)
│   ├── services/
│   │   ├── validation.py          # Validates transcript length, content, and PII
│   │   ├── preprocessing.py       # Cleans up and normalizes transcripts
│   │   ├── knowledge.py           # Retrieves information from JSON knowledge databases
│   │   ├── prompt_builder.py      # Combines template prompts with transcripts & context
│   │   ├── llm_service.py         # Interfaces with the LLM API provider (e.g., Grok)
│   │   ├── judge.py               # LLM-as-a-Judge validation for safety checks
│   │   └── clinical_note_service.py # Core orchestrator coordinating all services
│   ├── prompts/
│   │   ├── system_prompt.txt      # Base instructions for the transcriber model
│   │   └── user_prompt.txt        # Layout instructions for note generations
│   ├── knowledge/
│   │   ├── abbreviations.json     # Standard abbreviations dictionary
│   │   ├── terminology.json       # Clinical dental terms dictionary
│   │   ├── tooth_numbering.json   # Universal and FDI tooth definitions
│   │   └── soap_template.json     # Structure guidelines for SOAP notes
│   ├── models/
│   │   ├── request.py             # Pydantic schemas for request payloads
│   │   └── response.py            # Pydantic schemas for API outputs
│   ├── utils/
│   │   └── logger.py              # Unified logger configuration
│   └── config.py                  # Settings parsing using python-dotenv
├── main.py                        # Service entrypoint running Uvicorn server
├── tests/
│   ├── conftest.py                # Pytest configuration and global fixtures
│   └── test_api.py                # Health checks and endpoint integration tests
├── Dockerfile                     # Optimized multi-stage Docker build config
├── docker-compose.yml             # Local Docker services management
├── requirements.txt               # Base dependencies list
├── .env.example                   # Environment configuration template
└── .gitignore                     # Git tracking exclusions rules
```

---

## Clean Architecture Overview

This project is built around **Clean Architecture** principles:
1. **API Layer (`app/api`)**: Purely handles HTTP contracts, input/output serialization, and validations. It has no business logic.
2. **Orchestrator (`app/services/clinical_note_service.py`)**: Acts as the single entry interface for processing requests. Routes call the orchestrator, decoupling API endpoints from business execution flow.
3. **Core Services (`app/services`)**: Business logic is separated into standalone, cohesive service components (e.g., Validation, Preprocessing, Prompting, LLM, Evaluator). This keeps functions small, testable, and highly maintainable.

---

## Transcript Validation (Phase 2)

The transcript validation stage verifies raw transcript inputs meet clinical data guidelines and technical constraints before starting the orchestration pipeline. It executes the following checks:
* **Empty Verification**: Rejects empty transcripts or transcripts containing only whitespace.
* **Length Constraints**: Enforces that transcripts contain at least 20 characters and do not exceed 10,000 characters.
* **Dental Relevance Check**: Performs case-insensitive matching against a configurable list of common dental terms (e.g. *tooth*, *teeth*, *molar*, *incisor*, *cavity*, *crown*, *root canal*, *implant*).
* **ASR Confidence Scoring**: Includes a warning placeholder for integrating automated speech recognition (ASR) confidence scores in future development phases.

---

## Knowledge Service (Phase 4)

The **Knowledge Service** is responsible for loading and preparing domain knowledge to be used during later stages of prompt construction. This includes resolving and retrieving mappings for abbreviations, dental terminology definitions, Universal Tooth Numbering systems, and standard SOAP note layout templates from static JSON databases on disk.

### Architectural Decisions

#### Why Load Knowledge Separately from the Prompt?
Rather than hardcoding domain context directly inside LLM prompts, this project decouples knowledge management via a dedicated service due to several key architectural benefits:
1. **Separation of Concerns**: Decouples data fetching and validation from downstream prompt engineering layers (e.g., `PromptBuilderService`). This simplifies unit testing, mocking, and updating the database schemas independently.
2. **Context Window & Cost Control**: Instead of injecting the entire database into every single prompt, loading knowledge as a structured object enables downstream logic to filter and selectively insert only the relevant concepts (e.g. only dental abbreviations or terms detected in the patient encounter transcript), optimizing the model's context window usage.
3. **In-Memory Caching (Resource Optimization)**: The static dental knowledge files do not change per request. Reading them from disk on every API call degrades performance. By loading and caching them inside `KnowledgeService` upon the first request, we save I/O overhead.
4. **Failure Isolation & Schema Validation**: Pydantic models validate that the raw JSON files are syntactically and structurally correct before invoking the LLM. If a configuration file is missing or corrupted, the service fails immediately at the start of the pipeline rather than resulting in unpredictable behavior or wasted LLM API token costs.

---

## Local Setup Instructions

### 1. Create a Virtual Environment

Initialize a Python 3.12 virtual environment:

```bash
# Navigate to the project directory
cd ai_scriber

# Create the virtual environment
python3 -m venv .venv

# Activate the virtual environment
# On macOS / Linux:
source .venv/bin/activate
# On Windows (PowerShell):
# .venv\Scripts\Activate.ps1
```

### 2. Install Dependencies

Install all packages required for this phase:

```bash
pip install -r requirements.txt
```

### 3. Setup Configuration

Create a local environment configuration file from the template:

```bash
cp .env.example .env
```

You can customize the port, logging severity, or other variables inside the created `.env` file.

### 4. Run Locally

Start the development server with hot-reload enabled:

```bash
python main.py
```

Or run directly via Uvicorn:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The documentation and interactive UI will be available at:
* Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
* Redoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## Docker Setup Instructions

### 1. Build and Run

Launch the application container in development mode (with code mounting and hot-reload):

```bash
docker compose up --build
```

The container exposes port `8000` to your host machine. You can verify it by requesting the health check:

```bash
curl http://localhost:8000/health
```

Expected output:
```json
{
  "status": "healthy"
}
```

### 2. Stop the Container

```bash
docker compose down
```

---

## Testing

Run the automated test suite with `pytest`:

```bash
pytest
```

---

## Future Development Phases

1. **Phase 3: LLM Integration (Grok API)**
   * Connect `LLMService` to a live completions endpoint using structured JSON outputs.
   * Populate system/user prompts with detailed prompt engineering templates.
2. **Phase 4: LLM-as-a-Judge Evaluation**
   * Feed LLM completions into the `JudgeService` to test alignment, factual consistency, and accuracy.
3. **Phase 5: Cloud Deployment (AWS)**
   * Build production images and deploy to AWS ECS/Fargate behind an Application Load Balancer (ALB).
   * Integrate configuration loading with AWS Secrets Manager / Systems Manager (SSM) Parameter Store.
