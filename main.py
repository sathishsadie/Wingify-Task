from fastapi import FastAPI, File, UploadFile, Form, HTTPException
import os
import uuid

# CrewAI Imports
from crewai import Crew, Process
from agents import financial_analyst, verifier, investment_advisor, risk_assessor
from task import analyze_financial_document, investment_analysis, risk_assessment, verification

# DB Imports
from database import init_db, SessionLocal, AnalysisResult

app = FastAPI(title="Financial Analyzer - Live Response")

@app.on_event("startup")
def startup_event():
    """Initialize database and data directory on startup."""
    init_db()
    os.makedirs("data", exist_ok=True)

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Financial Document Analyzer API is running"}

def run_crew(query: str, file_path: str):
    """
    Executes the crew synchronously to get the result first.
    """
    financial_crew = Crew(
        agents=[financial_analyst, verifier, investment_advisor, risk_assessor],
        tasks=[verification, analyze_financial_document, investment_analysis, risk_assessment],
        process=Process.sequential,
        verbose=True
    )
    
    # Kickoff returns a CrewOutput object
    return financial_crew.kickoff(inputs={
        'query': query,
        'path': file_path
    })

def save_to_db(task_id: str, filename: str, query: str, result: str, status: str):
    """Utility to persist the result in the database."""
    db = SessionLocal()
    try:
        new_record = AnalysisResult(
            id=task_id,
            filename=filename,
            query=query,
            result=result,
            status=status
        )
        db.add(new_record)
        db.commit()
    finally:
        db.close()

@app.post("/analyze")
async def analyze_document(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document for investment insights")
):
    """
    Endpoint that processes the document, displays the output, 
    and then stores it in the DB.
    """
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDFs allowed.")
    
    task_id = str(uuid.uuid4())
    file_path = f"data/{task_id}_{file.filename}"
    
    # Save uploaded file to disk so the read_data_tool can access it
    content = await file.read()
    with open(file_path, "wb") as out_file:
        out_file.write(content)

    try:
        # Step 1: Run Crew and get Output first
        crew_result = run_crew(query, file_path)
        final_output = str(crew_result)

        # Step 2: Store the result in the Database
        save_to_db(task_id, file.filename, query, final_output, "SUCCESS")

        # Step 3: Return the output directly to the user
        return {
            "status": "COMPLETED",
            "task_id": task_id,
            "query": query,
            "analysis_result": final_output,
            "file_processed": file.filename
        }

    except Exception as e:
        # Save failure state to DB if something goes wrong
        save_to_db(task_id, file.filename, query, f"Error: {str(e)}", "FAILED")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Clean up the temporary file
        if os.path.exists(file_path):
            os.remove(file_path)

@app.get("/results/{task_id}")
async def get_stored_results(task_id: str):
    """Retrieve previously processed results from the database."""
    db = SessionLocal()
    record = db.query(AnalysisResult).filter(AnalysisResult.id == task_id).first()
    db.close()
    
    if record:
        return {
            "task_id": task_id,
            "status": record.status,
            "query": record.query,
            "analysis_result": record.result
        }
    raise HTTPException(status_code=404, detail="Result not found.")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)