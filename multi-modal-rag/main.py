"""
Complete FastAPI Backend for Multimodal RAG System
This is the main coordinator that handles everything
"""

from fastapi import FastAPI, UploadFile, Form,  File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import webbrowser
import threading
import time
import uvicorn
import os
from pathlib import Path

# Import your RAG components
from backend.core.rag.reader import LLMReader
from backend.core.retriever import MultimodalRetriever



# Create FastAPI app
app = FastAPI(
    title="Multimodal RAG API",
    description="API for querying documents using text and images",
    version="1.0.0"
)

# Frontend directory (place your index.html here)
FRONTEND_DIR = Path("frontend")

# Mount static files (serves files under /static/*)
if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")
else:
    print(f"Warning: frontend directory not found at {FRONTEND_DIR}. Create it and add index.html")


# Configure CORS - CRITICAL for frontend to work
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create temp directory for uploads
UPLOAD_DIR = Path("/tmp/multimodal_rag_uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Initialize RAG components (you can also do this per request)
# Uncomment if you want to initialize once at startup
# retriever = MultimodalRetriever(device="cuda")
# reader = LLMReader(provider="openai", openai_model="gpt-4o-mini")


@app.get("/")
async def root():
    index_path = FRONTEND_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="index.html not found in frontend folder")
    return FileResponse(index_path)
# ...existing code...


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "API is running"
    }


@app.post("/rag")
async def query_rag(
    query: str = Form(None), 
    image: UploadFile = None
):
    """
    Main RAG endpoint - handles text, image, or both queries
    
    Args:
        query: Text query (optional)
        image: Image file (optional)
    
    Returns:
        JSON with answer and contexts
    """

    try:
        # Validate input
        if not query and not image:
            raise HTTPException(
                status_code=400,
                detail="Please provide either a text query or an image"
            )
        
        # Initialize RAG components
        print("Initializing RAG components...")
        retriever = MultimodalRetriever(device="cpu")
        reader = LLMReader(provider="gemini")
        
        # Handle image upload
        image_path = None
        if image:
            print(f"Processing image: {image.filename}")
            # Save image to temp directory
            image_path = UPLOAD_DIR / image.filename
            with open(image_path, "wb") as f:
                content = await image.read()
                f.write(content)
            print(f"Image saved to: {image_path}")
        
        # Run retrieval + fusion
        print("Running retrieval...")
        results = retriever.fused_search(
            text_query=query,
            image_path=str(image_path) if image_path else None,
            top_k=10,
            text_weight=0.6,
            image_weight=0.4
        )

        print(f"Retrieved {len(results)} contexts"  )
        
        # Generate answer using LLM
        print("Generating answer...")
        response = reader.generate(
            query=query or "Describe the image",
            contexts=results,
            max_tokens=200
        )
        
        # Clean up uploaded image
        if image_path and image_path.exists():
            try:
                os.remove(image_path)
                print(f"Cleaned up: {image_path}")
            except Exception as e:
                print(f"Could not delete temp file: {e}")
        
        # Return response
        print(response['answer'])
        return {
            "query": query,
            "answer": response["answer"],
            "contexts": response["contexts"]
        }
        
    
    except HTTPException:
        raise
    
    except Exception as e:
        print(f"Error processing request: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    print(f"Global error: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc)
        }
    )


if __name__ == "__main__":
    print("=" * 50)
    print("Starting Multimodal RAG API Server")
    print("=" * 50)
    print("\n📍 Server will run at: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🏥 Health Check: http://localhost:8000/health")
    print("\n" + "=" * 50 + "\n")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Auto-reload on code changes
        log_level="info"
    )