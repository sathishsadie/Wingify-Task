# Financial Document Analyzer

## 📌 Project Overview

A comprehensive **financial document analysis API** that processes corporate reports, financial statements, and investment documents. The system leverages a **multi‑agent AI architecture (CrewAI + Google Gemini)** to:

* Extract key financial metrics
* Verify factual consistency
* Analyze investment opportunities
* Assess financial risks

The output is stored in a MySQL database and returned as a structured analysis report.

---

## 🧠 Engineering Approach

To debug and repair the project, the codebase was treated like a broken data pipeline and traced from API request → AI agents → database storage.

### Step‑by‑Step Methodology

1. **Execution Tracing**

   * Started from `main.py` FastAPI endpoints
   * Discovered only one agent & task was initialized — breaking the multi‑agent design

2. **Component Isolation**

   * **Tooling Layer (`tools.py`)** → Broken imports & invalid CrewAI tool structure
   * **Agent Layer (`agents.py`, `task.py`)** → Improper LLM initialization & wrong task assignment
   * **Data Layer (`database.py`, `main.py`)** → Missing final output persistence

3. **Iterative Refactoring**

   * Fix API keys & LLM initialization
   * Repair PDF extraction
   * Rebuild sequential multi‑agent pipeline:

   ```
   Verification → Financial Analysis → Investment Strategy → Risk Assessment
   ```

---

## 🐛 Bugs Found & Fixes

### 1. Broken LLM Initialization

**Problem:** Undefined `llm` variable caused runtime crash

**Fix:**

```python
LLM(model="gemini/gemini-2.5-flash", temperature=0.7)
```

Loaded securely from `.env`

---

### 2. Improper Tool Construction

**Problem:** Detached classes & invalid async methods

**Fix:**

* Converted to CrewAI `@tool` functions
* Replaced invalid PDF loader with `PyPDFLoader`
* Added text truncation & error handling

---

### 3. Incomplete Crew Assembly

**Problem:** Only one agent executed

**Fix:** Sequential pipeline added:

* financial_analyst
* verifier
* investment_advisor
* risk_assessor

---

### 4. Incorrect Task Delegation

**Fix Mapping:**

| Task                       | Agent              |
| -------------------------- | ------------------ |
| verification               | verifier           |
| analyze_financial_document | financial_analyst  |
| investment_analysis        | investment_advisor |
| risk_assessment            | risk_assessor      |

---

### 5. Prompt Engineering Improvements

Agents now:

* Avoid hallucinations
* Follow compliance constraints
* Use document‑grounded reasoning only

---

## 🚀 Setup & Installation

### 1. Prerequisites

* Python 3.10+
* MySQL Server (running locally or remote)

---

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

> ⚠ Maintain `crewai==0.130.0` to avoid dependency conflicts

---

### 3. Environment Variables

Create `.env` in project root:

```env
GOOGLE_API_KEY="your_google_api_key_here"
OPENAI_API_KEY="your_openai_api_key_here"
```

---

### 4. Database Configuration

Edit `database.py`:

```python
DATABASE_URL = "mysql+pymysql://root:root@localhost:3306/financial_db"
```

Tables auto‑initialize when the FastAPI server starts.

---

## ▶️ Running the Application

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Swagger UI:

```
http://localhost:8000/docs
```

---

## 📡 API Endpoints

### Health Check

**GET /**

```json
{
  "message": "Financial Document Analyzer API is running"
}
```

---

### Analyze Document

**POST /analyze**

Upload:

* `file` → PDF
* `query` → optional question

**Response**

```json
{
  "status": "COMPLETED",
  "task_id": "uuid",
  "query": "Analyze this financial document...",
  "analysis_result": "Detailed Markdown report",
  "file_processed": "report.pdf"
}
```

---

### Retrieve Stored Result

**GET /results/{task_id}**

```json
{
  "task_id": "uuid",
  "status": "SUCCESS",
  "query": "Analyze this financial document...",
  "analysis_result": "Detailed Markdown report"
}
```

---

## 🧩 System Architecture

```
FastAPI → CrewAI Agents → Gemini LLM → Analysis Report → MySQL Storage
```

Agents collaborate sequentially to produce a reliable financial analysis pipeline.

---

## 📜 License

For educational and research purposes.
