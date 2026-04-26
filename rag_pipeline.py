from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from transformers import T5Tokenizer, T5ForConditionalGeneration
import re
import requests# Configuration for models
MODELS_CONFIG = {
    "embedding": "all-MiniLM-L6-v2",
    "answer": "llm"  # Changed from "retrieval" to "llm" to use the new FLAN-T5 model
}

vector_store = None
# Global variables for lazy loading FLAN-T5
flan_t5_model = None
flan_t5_tokenizer = None


def load_flan_t5():
    """
    Lazy load FLAN-T5 model and tokenizer.
    """
    global flan_t5_model, flan_t5_tokenizer
    if flan_t5_model is None:
        print("Loading FLAN-T5 model...")
        flan_t5_tokenizer = T5Tokenizer.from_pretrained("google/flan-t5-small")
        flan_t5_model = T5ForConditionalGeneration.from_pretrained("google/flan-t5-small")
        print("FLAN-T5 model loaded successfully")
    return flan_t5_model, flan_t5_tokenizer


def clean_pdf_text(text):
    """
    Clean PDF text by removing noise and keeping only meaningful content.
    """
    # Step 1: Remove everything after "References" (case insensitive)
    references_match = re.search(r'\n[Rr]eferences?\n', text)
    if references_match:
        text = text[:references_match.start()]
    
    # Split into lines for processing
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        line = line.strip()
        
        # Skip empty lines
        if not line:
            continue
            
        # Step 2: Remove lines shorter than 30 characters
        if len(line) < 30:
            continue
            
        # Step 3: Remove lines containing specific terms
        if any(term in line.upper() for term in ["CVPR", "IEEE", "PROCEEDINGS"]):
            continue
            
        # Step 4: Remove lines that are mostly numbers or page number patterns
        # Remove lines like "1234–1240", "1-5", or standalone numbers
        if re.match(r'^[\d\s\-\–]+$', line) or re.match(r'^\d+[\-\–]\d+$', line):
            continue
            
        # Step 5: Remove citations like [1], [2], etc.
        line = re.sub(r'\[\d+\]', '', line)
        
        # Remove multiple spaces
        line = re.sub(r'\s+', ' ', line).strip()
        
        # Skip if line became empty after cleaning
        if not line or len(line) < 10:
            continue
            
        cleaned_lines.append(line)
    
    # Step 6: Join cleaned lines back into text
    cleaned_text = ' '.join(cleaned_lines)
    
    # Step 7: Clean up extra spaces and normalize
    cleaned_text = re.sub(r'\s+', ' ', cleaned_text).strip()
    
    return cleaned_text
    
def filter_chunks(docs):
    """
    Filter out low-quality chunks before storing in vector database.
    """
    filtered_docs = []
    
    for doc in docs:
        content = doc.page_content.strip()
        
        # Skip chunks shorter than 100 characters
        if len(content) < 100:
            continue
            
        # Skip chunks containing "References"
        if "references" in content.lower():
            continue
            
        # Skip chunks containing citations like [1], [2], etc.
        if re.search(r'\[\d+\]', content):
            continue
            
        # Skip chunks that are mostly numbers (more than 30% digits)
        total_chars = len(re.sub(r'\s', '', content))  # Remove whitespace for counting
        digit_chars = len(re.findall(r'\d', content))
        if total_chars > 0 and (digit_chars / total_chars) > 0.3:
            continue
            
        filtered_docs.append(doc)
    
    return filtered_docs


def clean_llm_output(text):
    """
    Clean LLM output by removing quotes, incomplete sentences, repeated text, and ensuring readability.
    """
    if not text:
        return text
    
    # Remove quotes
    text = text.replace('"', '').replace("'", "")
    
    # Split into sentences
    sentences = re.split(r'(?<=[.!?])\s+', text)
    
    complete_sentences = []
    seen = set()
    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
            
        # Skip incomplete sentences
        if sentence.endswith((':', '-', '—', '...', 'etc', 'e.g', 'i.e')):
            continue
            
        # Remove repeated text (sentence level)
        if sentence.lower() in seen:
            continue
        seen.add(sentence.lower())
        
        complete_sentences.append(sentence)
        
    # Join complete sentences back
    cleaned_text = ' '.join(complete_sentences)
    
    # Ensure proper sentence formatting (capitalize first letter of each sentence)
    cleaned_sentences = []
    for s in re.split(r'(?<=[.!?])\s+', cleaned_text):
        s = s.strip()
        if s:
            s = s[0].upper() + s[1:]
            cleaned_sentences.append(s)
            
    # Final cleanup
    cleaned_text = ' '.join(cleaned_sentences)
    cleaned_text = re.sub(r'\s+', ' ', cleaned_text).strip()
    
    return cleaned_text


def clean_context_for_llm(text):
    """
    Clean context text for LLM consumption while preserving paragraph structure.
    """
    if not text:
        return text
        
    # Remove references section if it exists
    references_match = re.search(r'\n[Rr]eferences?\n', text)
    if references_match:
        text = text[:references_match.start()]
        
    # Remove citations like [1], [1, 2], [1]-[3]
    text = re.sub(r'\[\d+(?:\s*,\s*\d+)*\]', '', text)
    text = re.sub(r'\[\d+\s*-\s*\d+\]', '', text)
    
    # Remove citations like (Author, 2019) or (2019)
    text = re.sub(r'\([A-Za-z\s\.,&]+(?:19|20)\d{2}[a-z]?\)', '', text)
    text = re.sub(r'\((?:19|20)\d{2}[a-z]?\)', '', text)
    
    # Split into lines to process individually
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        line = line.strip()
        
        # Skip empty lines
        if not line:
            cleaned_lines.append('')  # Preserve paragraph breaks
            continue
            
        # Skip broken or very short lines
        if len(line) < 15 and not line.endswith(('.', '!', '?')):
            continue
            
        # Skip lines that are mostly numbers or symbols
        alpha_count = sum(1 for c in line if c.isalpha())
        total_count = len(line.replace(' ', ''))
        if total_count > 0 and (alpha_count / total_count) < 0.5:
            continue
            
        # Skip lines containing specific noise patterns
        if any(pattern in line.upper() for pattern in ['FIGURE', 'TABLE', 'PAGE', 'VOL.', 'NO.']):
            continue
            
        # Clean up extra whitespace
        line = re.sub(r'\s+', ' ', line)
        
        cleaned_lines.append(line)
        
    # Join lines back, preserving paragraph structure
    result_parts = []
    current_paragraph = []
    
    for line in cleaned_lines:
        if line == '':
            if current_paragraph:
                result_parts.append(' '.join(current_paragraph))
                current_paragraph = []
        else:
            current_paragraph.append(line)
            
    if current_paragraph:
        result_parts.append(' '.join(current_paragraph))
        
    # Filter to ensure meaningful paragraphs
    final_paragraphs = []
    for para in result_parts:
        if not para.strip():
            continue
        # Keep if it seems like a meaningful paragraph or full sentence
        if para.endswith(('.', '!', '?', '"', "'")) or len(para) > 40:
            final_paragraphs.append(para)
            
    final_text = '\n\n'.join(final_paragraphs)
    
    return final_text.strip()


def process_document(file_path):
    """
    Process a PDF document: load, clean, split into chunks, create embeddings, and store in FAISS.
    
    Args:
        file_path (str): Path to the PDF file
        
    Returns:
        str: Success message or error message
    """
    global vector_store
    
    loader = PyPDFLoader(file_path)
    documents = loader.load()
    
    # Clean the text in each document
    cleaned_documents = []
    for doc in documents:
        cleaned_content = clean_pdf_text(doc.page_content)
        if cleaned_content.strip():  # Only keep documents with meaningful content
            doc.page_content = cleaned_content
            cleaned_documents.append(doc)
    
    if not cleaned_documents:
        return "No meaningful content found in document after cleaning."
    
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000, 
        chunk_overlap=200,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    docs = splitter.split_documents(cleaned_documents)
    
    # Filter out low-quality chunks
    filtered_docs = filter_chunks(docs)
    
    if not filtered_docs:
        return "No meaningful content chunks found after filtering."
    
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vector_store = FAISS.from_documents(filtered_docs, embeddings)
    
    return "Document processed successfully"


def query_document(query, mode="retrieval", model="phi3"):
    """
    Query the document using the specified model.
    
    Args:
        query (str): The user's question
        mode (str): The mode type to use ("retrieval", "ollama")
        model (str): The Ollama model to use if mode is "ollama"
    
    Returns:
        str: The formatted answer
    """
    global vector_store

    # Step 0: Guard — only bail if store is truly empty
    if vector_store is None:
        return "Answer not found in document."

    # Route to appropriate model handler
    if mode == "retrieval":
        return handle_retrieval_query(query)
    elif mode == "ollama":
        return handle_llm_query(query, model)
    else:
        # Future models can be added here
        return f"Mode '{mode}' not implemented yet."


def handle_retrieval_query(query):
    """
    Handle retrieval-based queries using semantic search.
    """
    # Step 1: Retrieve top 2 chunks via FAISS similarity search
    docs = vector_store.similarity_search(query, k=2)

    if not docs:
        return "Answer not found in document."

    # Step 2: Clean and format the most relevant chunk
    top_chunk = docs[0].page_content.strip()
    
    # Clean up the text
    cleaned_answer = clean_answer_text(top_chunk)
    
    # Format as clean paragraph
    return f"Answer:\n{cleaned_answer}"


def handle_llm_query(query, model="phi3"):
    """
    Handle queries using local Ollama LLM with retrieved context.
    """
    # Step 1: Retrieve top 5 chunks via FAISS similarity search with scores
    results = vector_store.similarity_search_with_score(query, k=5)

    if not results:
        return "Answer not found in document."

    # Sort by score (FAISS uses L2 distance, lower score is better)
    results.sort(key=lambda x: x[1])

    # Keep top 2 chunks
    top_results = results[:2]

    # Print retrieved chunks for debugging
    print("--- Retrieved Chunks ---")
    for i, (doc, score) in enumerate(top_results):
        print(f"Chunk {i+1} (Score: {score:.4f}):\n{doc.page_content.strip()[:200]}...\n")
    print("------------------------")

    docs = [doc for doc, score in top_results]

    # Build clean context from top 2 chunks
    context_parts = []
    for doc in docs:
        cleaned_chunk = clean_context_for_llm(doc.page_content.strip())
        if cleaned_chunk:
            context_parts.append(cleaned_chunk)
    
    context = '\n\n---\n\n'.join(context_parts)
    
    if not context.strip():
        context = docs[0].page_content.strip()

    # Step 2: Determine question type and adjust rules
    query_lower = query.lower()
    
    if "what is this document about" in query_lower:
        rules = """- Be accurate and grounded in context
- Summarize the main topic of the context
- Answer in 2–4 sentences
- Do NOT repeat raw text"""
    elif "explain" in query_lower or "simple" in query_lower:
        rules = """- Be accurate and grounded in context
- Explain the concepts simply using easy, beginner-friendly language
- Answer in 2–4 sentences
- Do NOT repeat raw text"""
    elif "title" in query_lower or "name" in query_lower:
        rules = """- Extract the title or name from the context
- Return ONLY the title-like phrase, no extra text
- Do NOT give one-word answers unless the title is a single word"""
    else:
        rules = """- Be accurate and grounded in context
- Answer in 2–4 sentences
- If asked to explain simply, use easy language
- Do NOT repeat raw text
- Do NOT give one-word answers"""

    # Step 3: Build prompt
    prompt = f"""You are an expert assistant that explains documents clearly.

Use ONLY the context below to answer.

Rules:
{rules}

Context:
{context}

Question:
{query}

Answer:"""

    try:
        # Step 3: Send to LLM
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": model,
                "prompt": prompt,
                "stream": False
            },
            timeout=30
        )
        response.raise_for_status()
        result = response.json()
        answer = result.get("response", "").strip()
        
        cleaned_answer = clean_llm_output(answer)
        
        # If answer is too short and not a title request, regenerate once
        word_count = len(cleaned_answer.split())
        if word_count < 10 and "title" not in query_lower and "name" not in query_lower:
            print(f"Answer too short ({word_count} words). Regenerating with stronger prompt...")
            stronger_prompt = f"""You are an expert assistant. You MUST provide a detailed, complete answer using ONLY the context below. Give a thorough explanation with multiple sentences. Do not give a one-word answer.

Context:
{context}

Question:
{query}

Detailed Answer:"""
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": model,
                    "prompt": stronger_prompt,
                    "stream": False
                },
                timeout=30
            )
            response.raise_for_status()
            result = response.json()
            answer = result.get("response", "").strip()
            cleaned_answer = clean_llm_output(answer)
            
        if not cleaned_answer:
            raise ValueError("Empty response from LLM")
            
        return f"Answer:\n{cleaned_answer}"
        
    except Exception as e:
        print(f"LLM generation failed: {e}")
        # Fallback to returning context
        fallback_answer = clean_answer_text(docs[0].page_content.strip())
        return f"Answer:\n{fallback_answer}"


# Future model handlers can be added here:
# def handle_llm_query(query):
#     """Handle queries using LLM."""
#     # Implementation for LLM-based answers
#     pass


def clean_answer_text(text):
    """
    Clean answer text by removing citations, references, and broken sentences.
    """
    # Remove any remaining citations like [1], [2], etc.
    text = re.sub(r'\[\d+\]', '', text)
    
    # Remove references to references
    text = re.sub(r'\b[Rr]eferences?\b', '', text)
    
    # Clean up extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Remove broken sentences (sentences that are too short or end abruptly)
    sentences = re.split(r'(?<=[.!?])\s+', text)
    cleaned_sentences = []
    
    for sentence in sentences:
        sentence = sentence.strip()
        # Skip sentences shorter than 10 characters or that seem incomplete
        if len(sentence) >= 10 and not sentence.endswith((':', '-', '—')):
            cleaned_sentences.append(sentence)
    
    # Join back into a clean paragraph
    return ' '.join(cleaned_sentences).strip()
