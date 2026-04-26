from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
import requests
from rag_pipeline import process_document, query_document, MODELS_CONFIG

app = FastAPI()

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "data"
os.makedirs(UPLOAD_DIR, exist_ok=True)


def get_model_response(query: str, mode: str, model: str = "phi3"):
    """
    Route queries to appropriate model handlers.
    Easy to extend with new models.
    """
    # Call the unified query_document function
    return query_document(query, mode, model)


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        if not file.filename.endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Only PDF files are supported")
        
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        
        with open(file_path, "wb") as buffer:
            buffer.write(await file.read())
        
        result = process_document(file_path)
        return {"status": "success", "message": result}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@app.get("/query")
async def query(q: str, mode: str = "retrieval", model: str = "phi3"):
    try:
        if not q or q.strip() == "":
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        answer = get_model_response(q, mode, model)
        return {"status": "success", "answer": answer}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")


@app.get("/config")
async def get_config():
    """Get current model configuration."""
    return {"status": "success", "config": MODELS_CONFIG}

@app.get("/ollama-status")
async def get_ollama_status():
    """Check if the local Ollama instance is running and accessible."""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        return {"status": "success", "available": response.status_code == 200}
    except Exception:
        return {"status": "success", "available": False}