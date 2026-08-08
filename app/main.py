"""
FastAPI Backend for FinSight AI Semantic Search

Modern async API providing semantic search endpoints for financial content.

Endpoints:
- POST /api/search - Semantic search
- GET /api/similar/{article_id} - Find similar articles
- GET /api/stats - Get index statistics
- GET /api/health - Health check

Technology: FastAPI + ChromaDB + Sentence Transformers
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import logging
import sys
import os

# Add parent directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.ai_core.semantic_engine import SemanticEngine, SemanticAnalyzer

# Initialize FastAPI app
app = FastAPI(
    title="FinSight AI - Semantic Search API",
    description="AI-powered semantic search for financial content using transformer models",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global semantic engine instance
semantic_engine: Optional[SemanticEngine] = None
semantic_analyzer: Optional[SemanticAnalyzer] = None


# Pydantic models for request/response
class SearchRequest(BaseModel):
    """Request model for semantic search."""
    query: str = Field(..., min_length=3, max_length=500, description="Search query")
    n_results: int = Field(default=10, ge=1, le=50, description="Number of results")
    similarity_threshold: float = Field(default=0.0, ge=0.0, le=1.0, description="Minimum similarity score")
    filter_category: Optional[str] = Field(default=None, description="Filter by category")


class SearchResult(BaseModel):
    """Response model for search results."""
    id: str
    title: str
    url: str
    category: str
    similarity_score: float
    word_count: int
    author: str
    tags: List[str]
    excerpt: str
    matched_query: str


class SearchResponse(BaseModel):
    """Response model for search endpoint."""
    query: str
    total_results: int
    processing_time_ms: float
    results: List[SearchResult]


class SimilarArticlesResponse(BaseModel):
    """Response model for similar articles."""
    reference_article_id: str
    total_results: int
    results: List[Dict[str, Any]]


class StatsResponse(BaseModel):
    """Response model for statistics."""
    total_documents: int
    embedding_dimension: int
    model_name: str
    categories: Dict[str, int]
    average_word_count: float
    collection_name: str
    last_updated: str


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str
    timestamp: str
    engine_loaded: bool
    total_documents: int


class AnalysisResponse(BaseModel):
    """Response model for query analysis."""
    query: str
    found_results: bool
    total_results: int
    average_similarity: float
    top_result_score: Optional[float]
    category_distribution: Dict[str, int]
    top_articles: List[Dict[str, Any]]


# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize the semantic engine on startup."""
    global semantic_engine, semantic_analyzer
    
    try:
        logger.info("🚀 Initializing FinSight AI Semantic Engine...")
        
        semantic_engine = SemanticEngine(
            model_name="all-MiniLM-L6-v2",
            chroma_persist_dir="data/chroma_db",
            collection_name="financial_articles"
        )
        
        semantic_analyzer = SemanticAnalyzer(semantic_engine)
        
        # Log stats
        stats = semantic_engine.get_statistics()
        logger.info(f"✅ Engine loaded: {stats['total_documents']} documents indexed")
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize semantic engine: {e}")
        # Don't fail startup, but engine will be None


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("🔄 Shutting down FinSight AI...")


# API Endpoints

@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": "FinSight AI - Semantic Search API",
        "version": "1.0.0",
        "description": "AI-powered semantic search for financial content",
        "technology": "FastAPI + ChromaDB + Sentence Transformers",
        "endpoints": {
            "search": "/api/search",
            "similar": "/api/similar/{article_id}",
            "stats": "/api/stats",
            "health": "/api/health",
            "analyze": "/api/analyze",
            "docs": "/docs"
        }
    }


@app.get("/api/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """Health check endpoint."""
    engine_loaded = semantic_engine is not None
    total_docs = 0
    
    if engine_loaded:
        try:
            stats = semantic_engine.get_statistics()
            total_docs = stats.get('total_documents', 0)
        except Exception as e:
            logger.warning(f"Could not retrieve statistics: {e}")
    
    return HealthResponse(
        status="healthy" if engine_loaded else "degraded",
        timestamp=datetime.now().isoformat(),
        engine_loaded=engine_loaded,
        total_documents=total_docs
    )


@app.get("/api/stats", response_model=StatsResponse, tags=["System"])
async def get_statistics():
    """Get index statistics."""
    if semantic_engine is None:
        raise HTTPException(status_code=503, detail="Semantic engine not initialized")
    
    try:
        stats = semantic_engine.get_statistics()
        return StatsResponse(**stats)
        
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/search", response_model=SearchResponse, tags=["Search"])
async def semantic_search(request: SearchRequest):
    """
    Perform semantic search on financial articles.
    
    This endpoint uses transformer-based embeddings to find semantically similar
    articles based on the meaning of the query, not just keyword matching.
    """
    if semantic_engine is None:
        raise HTTPException(status_code=503, detail="Semantic engine not initialized")
    
    try:
        start_time = datetime.now()
        
        # Perform semantic search
        results = semantic_engine.semantic_search(
            query=request.query,
            n_results=request.n_results,
            similarity_threshold=request.similarity_threshold,
            filter_category=request.filter_category
        )
        
        # Calculate processing time
        processing_time = (datetime.now() - start_time).total_seconds() * 1000
        
        # Convert to response model
        search_results = [SearchResult(**result) for result in results]
        
        return SearchResponse(
            query=request.query,
            total_results=len(search_results),
            processing_time_ms=round(processing_time, 2),
            results=search_results
        )
        
    except Exception as e:
        logger.error(f"Search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/similar/{article_id}", response_model=SimilarArticlesResponse, tags=["Search"])
async def find_similar_articles(
    article_id: str,
    n_results: int = Query(default=5, ge=1, le=20),
    similarity_threshold: float = Query(default=0.5, ge=0.0, le=1.0)
):
    """
    Find articles semantically similar to a given article.
    
    Uses vector similarity in the embedding space to find related content.
    """
    if semantic_engine is None:
        raise HTTPException(status_code=503, detail="Semantic engine not initialized")
    
    try:
        results = semantic_engine.find_similar_articles(
            article_id=article_id,
            n_results=n_results,
            similarity_threshold=similarity_threshold
        )
        
        if not results:
            raise HTTPException(status_code=404, detail=f"Article {article_id} not found or no similar articles")
        
        return SimilarArticlesResponse(
            reference_article_id=article_id,
            total_results=len(results),
            results=results
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error finding similar articles: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analyze", response_model=AnalysisResponse, tags=["Analysis"])
async def analyze_query(request: SearchRequest):
    """
    Analyze a query and provide relevance insights.
    
    Returns detailed analysis including category distribution, similarity scores,
    and top matching articles.
    """
    if semantic_analyzer is None:
        raise HTTPException(status_code=503, detail="Semantic analyzer not initialized")
    
    try:
        analysis = semantic_analyzer.analyze_query_relevance(
            query=request.query,
            top_n=request.n_results
        )
        
        return AnalysisResponse(**analysis)
        
    except Exception as e:
        logger.error(f"Analysis error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/categories", tags=["System"])
async def get_categories():
    """Get list of available categories."""
    if semantic_engine is None:
        raise HTTPException(status_code=503, detail="Semantic engine not initialized")
    
    try:
        stats = semantic_engine.get_statistics()
        categories = stats.get('categories', {})
        
        return {
            "total_categories": len(categories),
            "categories": [
                {
                    "name": name,
                    "article_count": count
                }
                for name, count in sorted(categories.items(), key=lambda x: x[1], reverse=True)
            ]
        }
        
    except Exception as e:
        logger.error(f"Error getting categories: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/compare", tags=["Analysis"])
async def compare_texts(text1: str, text2: str):
    """
    Compare semantic similarity between two texts.
    
    Returns a similarity score between 0.0 (completely different) and 1.0 (identical meaning).
    """
    if semantic_analyzer is None:
        raise HTTPException(status_code=503, detail="Semantic analyzer not initialized")
    
    if not text1 or not text2:
        raise HTTPException(status_code=400, detail="Both text1 and text2 are required")
    
    try:
        similarity = semantic_analyzer.compare_texts_semantic_similarity(text1, text2)
        
        return {
            "text1_preview": text1[:100] + "..." if len(text1) > 100 else text1,
            "text2_preview": text2[:100] + "..." if len(text2) > 100 else text2,
            "similarity_score": round(similarity, 4),
            "interpretation": (
                "Very similar" if similarity > 0.8 else
                "Similar" if similarity > 0.6 else
                "Somewhat related" if similarity > 0.4 else
                "Loosely related" if similarity > 0.2 else
                "Not related"
            )
        }
        
    except Exception as e:
        logger.error(f"Comparison error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Custom 404 handler."""
    return {
        "error": "Not Found",
        "detail": "The requested resource was not found",
        "path": str(request.url)
    }


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Custom 500 handler."""
    logger.error(f"Internal server error: {exc}")
    return {
        "error": "Internal Server Error",
        "detail": "An internal error occurred. Please try again later."
    }


if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Starting FinSight AI API Server...")
    print("📊 Interactive docs: http://localhost:8000/docs")
    print("📖 ReDoc: http://localhost:8000/redoc")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Enable auto-reload for development
        log_level="info"
    )