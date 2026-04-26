# RAG Local - Document Q&A System

A lightweight, self-contained RAG (Retrieval-Augmented Generation) system that allows you to upload PDF documents and ask questions about their content.

## Features

- 📄 **PDF Upload**: Drag & drop or click to upload PDF files
- 🔍 **Semantic Search**: Uses embeddings to find and rank relevant document chunks
- 🧠 **Intelligent Generation**: Uses a local LLM (Ollama - phi3) to generate accurate, natural language answers from the context
- 🎨 **Modern UI**: Clean, dark-themed web interface
- ⚡ **Smart Context Cleaning**: Automatically cleans documents, removes citations, and builds high-quality context
- 🔒 **Fully Local**: Runs entirely on your machine without sending data to external APIs

## Technology Stack

- **Backend**: FastAPI + Python
- **Frontend**: Vanilla HTML/CSS/JavaScript
- **Vector DB**: FAISS
- **Embeddings**: HuggingFace (all-MiniLM-L6-v2)
- **PDF Processing**: PyPDF + LangChain
- **LLM**: Ollama (phi3 model)

## Project Structure

```
rag-local/
├── app.py                 # FastAPI backend
├── rag_pipeline.py        # RAG logic (document processing & querying)
├── index.html             # Frontend UI
├── requirements.txt       # Python dependencies
├── data/                  # Uploaded PDFs directory
└── README.md             # This file
```

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- **Ollama** installed and running locally with the `phi3` model (`ollama pull phi3`)

### Setup

1. **Clone/navigate to project directory**:
   ```bash
   cd rag-local
   ```

2. **Create virtual environmentClean and finalize the project.

Add:
- proper folder structure
- requirements.txt
- README.md with:
  - project description
  - how to run
  - example usage

Ensure:
- no unnecessary code
- everything runs cleanly** (recommended):
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment**:
   
   **Windows**:
   ```bash
   venv\Scripts\activate
   ```
   
   **macOS/Linux**:
   ```bash
   source venv/bin/activate
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

You need to run **two servers**: the backend (FastAPI) and serve the frontend.

### Option 1: Using Two Terminals (Recommended)

**Terminal 1 - Start FastAPI Backend**:
```bash
uvicorn app:app --reload
```
- Backend runs on: `http://localhost:8000`
- API endpoints available at: `http://localhost:8000/docs`

**Terminal 2 - Serve Frontend**:
```bash
python -m http.server 8001
```
- Frontend runs on: `http://localhost:8001`

### Option 2: Using Single Script

Create `run.bat` (Windows) or `run.sh` (macOS/Linux) to start both automatically.

**Windows (run.bat)**:
```batch
@echo off
start cmd /k "uvicorn app:app --reload"
timeout /t 2
start cmd /k "python -m http.server 8001"
start http://localhost:8001
```

**macOS/Linux (run.sh)**:
```bash
#!/bin/bash
uvicorn app:app --reload &
sleep 2
python -m http.server 8001 &
open http://localhost:8001
```

Then run:
```bash
chmod +x run.sh
./run.sh
```

## Usage

1. **Open Frontend**: Navigate to `http://localhost:8001` in your browser
2. **Upload PDF**: 
   - Click the upload area or drag & drop a PDF file
   - Wait for the confirmation message
3. **Ask Questions**:
   - Type your question in the input box
   - Press Enter or click "Ask"
   - View the answer extracted from the document

## Example

1. Upload a PDF about "Machine Learning Basics"
2. Ask: "What is supervised learning?"
3. Get relevant sentences from the document as the answer

## API Endpoints

### POST /upload
Upload and process a PDF file.

**Request**:
```bash
curl -X POST -F "file=@document.pdf" http://localhost:8000/upload
```

**Response**:
```json
{
  "status": "success",
  "message": "Document processed successfully"
}
```

### GET /query
Query the uploaded document.

**Request**:
```bash
curl "http://localhost:8000/query?q=What%20is%20the%20main%20topic%3F"
```

**Response**:
```json
{
  "status": "success",
  "answer": "The document discusses machine learning concepts and applications..."
}
```

## Configuration

### Vector Store & RAG Settings
- **Chunk Size**: 1000 characters
- **Chunk Overlap**: 200 characters
- **Retrieval**: Searches top 5 chunks, sorts by score, and keeps the top 2 for clean context.
- **Dynamic Prompting**: Automatically adjusts rules for summaries, simple explanations, titles, or general Q&A.

### Embedding Model
- Model: `all-MiniLM-L6-v2` (384-dimensional embeddings)
- Size: ~80MB (downloaded on first use)

## Troubleshooting

### Ollama LLM Errors
- Make sure Ollama is installed and running (`http://localhost:11434` should respond).
- Ensure you have pulled the `phi3` model via terminal: `ollama pull phi3`.

### "Connection refused" error
- Make sure FastAPI backend is running: `uvicorn app:app --reload`
- Check that it's running on `http://localhost:8000`

### "CORS error" in browser console
- Ensure FastAPI CORS middleware is enabled in `app.py`
- Both frontend and backend should be running

### PDF upload fails
- Check that the file is a valid PDF
- Ensure `data/` folder exists and is writable
- Check available disk space

### Slow response time
- First query downloads embeddings model (~80MB)
- Subsequent queries are faster
- Consider using GPU if processing large documents

## Limitations

- **Single Document**: System stores one document at a time (new upload replaces old)
- **Document Size**: Works best with PDFs up to a few hundred pages
- **Language**: Primarily optimized for English text

## Future Improvements

- [ ] Multiple document support
- [ ] Document comparison
- [ ] Citation tracking
- [ ] Custom embeddings model
- [ ] Support for choosing different local LLMs dynamically
- [ ] Search history
- [ ] Document metadata

## License

MIT License - Feel free to use and modify

## Support

For issues or questions, check:
1. Console error messages in browser DevTools (F12)
2. Terminal output from `uvicorn` and `http.server`
3. Ensure all dependencies are installed: `pip install -r requirements.txt`

---

**Built with ❤️ | Lightweight RAG System**
