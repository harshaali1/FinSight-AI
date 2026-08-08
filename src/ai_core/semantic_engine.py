"""
FinSight AI - Semantic Search Engine (PRODUCTION-READY)
Complete implementation with Sentence Transformers + ChromaDB
"""

import os
import logging
from typing import List, Dict, Optional
from datetime import datetime
import numpy as np

from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
from sklearn.metrics.pairwise import cosine_similarity


class SemanticEngine:
    """Production semantic search engine for financial content."""
    
    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        chroma_persist_dir: str = "data/chroma_db",
        collection_name: str = "financial_articles",
        device: str = "cpu"
    ):
        self.model_name = model_name
        self.chroma_persist_dir = chroma_persist_dir
        self.collection_name = collection_name
        self.device = device
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Load model
        self.logger.info(f"Loading model: {model_name}")
        self.model = SentenceTransformer(model_name, device=device)
        
        # Initialize ChromaDB (NEW API)
        os.makedirs(chroma_persist_dir, exist_ok=True)
        self.client = chromadb.PersistentClient(path=chroma_persist_dir)
        
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "Financial articles embeddings"}
        )
        
        self.logger.info("✅ Semantic engine initialized")
    
    def generate_embedding(self, text: str) -> np.ndarray:
        """Generate 384-dim embedding for text."""
        embedding = self.model.encode(
            text,
            convert_to_numpy=True,
            normalize_embeddings=True
        )
        return embedding
    
    def generate_embeddings_batch(
        self,
        texts: List[str],
        batch_size: int = 32,
        show_progress: bool = True
    ) -> np.ndarray:
        """Generate embeddings for multiple texts."""
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=show_progress,
            convert_to_numpy=True,
            normalize_embeddings=True
        )
        return embeddings
    
    def index_articles(
        self,
        articles: List[Dict],
        batch_size: int = 32,
        clear_existing: bool = False
    ) -> int:
        """Index articles with AI embeddings."""
        if clear_existing:
            try:
                self.client.delete_collection(self.collection_name)
            except:
                pass  # Collection might not exist
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"description": "Financial articles embeddings"}
            )
        
        if not articles:
            return 0
        
        documents = []
        metadatas = []
        ids = []
        
        for i, article in enumerate(articles):
            title = article.get('title', '')
            content = article.get('content', '')
            summary = article.get('summary', '')
            
            full_text = f"{title}. {summary}. {content[:1000]}"
            
            if len(full_text.strip()) < 50:
                continue
            
            documents.append(full_text)
            metadatas.append({
                'title': title,
                'url': article.get('url', ''),
                'category': article.get('category', 'General'),
                'word_count': article.get('word_count', 0),
                'author': article.get('author', 'Unknown'),
                'tags': ','.join(article.get('tags', [])),
                'indexed_at': datetime.now().isoformat()
            })
            ids.append(str(article.get('id', f'article_{i}')))
        
        if not documents:
            return 0
        
        # Generate embeddings
        embeddings = self.generate_embeddings_batch(
            documents,
            batch_size=batch_size,
            show_progress=True
        )
        
        # Add to ChromaDB
        indexed = 0
        for i in range(0, len(documents), batch_size):
            end = min(i + batch_size, len(documents))
            try:
                self.collection.add(
                    embeddings=embeddings[i:end].tolist(),
                    documents=documents[i:end],
                    metadatas=metadatas[i:end],
                    ids=ids[i:end]
                )
                indexed += (end - i)
            except Exception as e:
                self.logger.error(f"Error indexing batch: {e}")
        
        # ChromaDB PersistentClient auto-persists (no .persist() needed)
        self.logger.info(f"✅ Indexed {indexed} articles")
        return indexed
    
    def semantic_search(
        self,
        query: str,
        n_results: int = 10,
        similarity_threshold: float = 0.0,
        filter_category: Optional[str] = None
    ) -> List[Dict]:
        """Perform semantic search."""
        query_embedding = self.generate_embedding(query)
        
        where_filter = None
        if filter_category:
            where_filter = {"category": filter_category}
        
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=n_results,
            where=where_filter
        )
        
        search_results = []
        if results and results['ids'] and len(results['ids'][0]) > 0:
            for i in range(len(results['ids'][0])):
                distance = results['distances'][0][i]
                # Convert distance to similarity (for cosine distance with normalized embeddings)
                # Distance ranges from 0 (identical) to 2 (opposite)
                # Similarity should range from 1.0 (identical) to 0.0 (opposite)
                similarity = max(0.0, 1.0 - (distance / 2.0))  # Normalize to 0-1 range
                
                if similarity < similarity_threshold:
                    continue
                
                metadata = results['metadatas'][0][i]
                document = results['documents'][0][i]
                
                search_results.append({
                    'id': results['ids'][0][i],
                    'title': metadata.get('title', 'Unknown'),
                    'url': metadata.get('url', ''),
                    'category': metadata.get('category', 'General'),
                    'similarity_score': round(float(similarity), 4),
                    'word_count': metadata.get('word_count', 0),
                    'author': metadata.get('author', 'Unknown'),
                    'tags': metadata.get('tags', '').split(','),
                    'excerpt': document[:300] + '...',
                    'matched_query': query
                })
        
        return search_results
    
    def find_similar_articles(
        self,
        article_id: str,
        n_results: int = 5,
        similarity_threshold: float = 0.5
    ) -> List[Dict]:
        """Find similar articles."""
        ref_article = self.collection.get(
            ids=[str(article_id)],
            include=['embeddings', 'metadatas']
        )
        
        if not ref_article or not ref_article['embeddings']:
            return []
        
        ref_embedding = ref_article['embeddings'][0]
        results = self.collection.query(
            query_embeddings=[ref_embedding],
            n_results=n_results + 1
        )
        
        similar = []
        for i in range(1, len(results['ids'][0])):
            distance = results['distances'][0][i]
            similarity = 1 - distance
            
            if similarity < similarity_threshold:
                continue
            
            metadata = results['metadatas'][0][i]
            similar.append({
                'id': results['ids'][0][i],
                'title': metadata.get('title'),
                'url': metadata.get('url'),
                'category': metadata.get('category'),
                'similarity_score': round(float(similarity), 4),
                'word_count': metadata.get('word_count', 0)
            })
        
        return similar
    
    def get_statistics(self) -> Dict:
        """Get system statistics."""
        total_docs = self.collection.count()
        
        return {
            'total_documents': total_docs,
            'embedding_dimension': 384,
            'model_name': self.model_name,
            'collection_name': self.collection_name,
            'last_updated': datetime.now().isoformat()
        }


class SemanticAnalyzer:
    """Advanced semantic analysis."""
    
    def __init__(self, engine: SemanticEngine):
        self.engine = engine
        self.logger = logging.getLogger(__name__)
    
    def analyze_query_relevance(self, query: str, top_n: int = 10) -> Dict:
        """Analyze query relevance."""
        results = self.engine.semantic_search(query, n_results=top_n)
        
        if not results:
            return {
                'query': query,
                'found_results': False,
                'message': 'No relevant articles found'
            }
        
        avg_similarity = np.mean([r['similarity_score'] for r in results])
        categories = {}
        for result in results:
            cat = result['category']
            categories[cat] = categories.get(cat, 0) + 1
        
        return {
            'query': query,
            'found_results': True,
            'total_results': len(results),
            'average_similarity': round(avg_similarity, 4),
            'top_result_score': results[0]['similarity_score'],
            'category_distribution': categories,
            'top_articles': [
                {
                    'title': r['title'],
                    'score': r['similarity_score'],
                    'category': r['category']
                } for r in results[:5]
            ]
        }
    
    def compare_texts_semantic_similarity(self, text1: str, text2: str) -> float:
        """Compare two texts semantically."""
        try:
            emb1 = self.engine.generate_embedding(text1)
            emb2 = self.engine.generate_embedding(text2)
            
            similarity = cosine_similarity(
                emb1.reshape(1, -1),
                emb2.reshape(1, -1)
            )[0][0]
            
            return float(similarity)
        except Exception as e:
            self.logger.error(f"Comparison failed: {e}")
            return 0.0