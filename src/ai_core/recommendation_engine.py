"""
FinSight AI - Content-Based Recommendation Engine
A proper recommendation system for financial content

This is NOT a search engine. This is a recommendation system that:
1. Recommends similar articles based on content (content-based filtering)
2. Suggests trending/popular articles
3. Provides reasoning for recommendations
4. Uses semantic AI to understand financial concepts

Architecture: Uses existing SemanticEngine for embeddings, adds recommendation logic
"""

import logging
import random
from typing import List, Dict, Optional, Any
from collections import defaultdict
import re


class RecommendationEngine:
    """
    Content-Based Recommendation Engine for Financial Articles
    
    Uses semantic similarity to recommend articles based on:
    - Content similarity (main recommendation type)
    - Trending/popular content
    - Category-based suggestions
    """
    
    def __init__(self, semantic_engine):
        """
        Initialize recommendation engine with semantic capabilities.
        
        Args:
            semantic_engine: SemanticEngine instance for embeddings and similarity
        """
        self.semantic_engine = semantic_engine
        self.logger = logging.getLogger(__name__)
        self.logger.info("🎯 Recommendation Engine initialized")
        
        # Financial topic keywords for better recommendation reasoning
        self.financial_topics = {
            'portfolio': ['diversification', 'allocation', 'rebalancing', 'optimization'],
            'risk': ['volatility', 'management', 'assessment', 'tolerance', 'hedging'],
            'investment': ['stocks', 'bonds', 'etf', 'mutual funds', 'returns'],
            'trading': ['technical', 'analysis', 'charts', 'indicators', 'strategies'],
            'cryptocurrency': ['bitcoin', 'blockchain', 'crypto', 'digital currency'],
            'retirement': ['401k', 'pension', 'planning', 'savings', 'ira'],
            'valuation': ['dcf', 'multiples', 'intrinsic value', 'market cap'],
            'economics': ['gdp', 'inflation', 'monetary policy', 'fiscal policy']
        }
    
    def recommend_similar_articles(
        self, 
        source_content: str, 
        n_recommendations: int = 10,
        similarity_threshold: float = 0.0,
        exclude_ids: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        CORE RECOMMENDATION FUNCTION: Content-Based Filtering
        
        Given article content, find and recommend semantically similar articles.
        This is the primary recommendation method.
        
        Args:
            source_content: The article/content to base recommendations on
            n_recommendations: Number of articles to recommend
            similarity_threshold: Minimum similarity score (0.0-1.0)
            exclude_ids: Article IDs to exclude (e.g., the source article itself)
        
        Returns:
            List of recommended articles with metadata and reasoning
        """
        self.logger.info(f"🎯 Generating content-based recommendations (n={n_recommendations})")
        
        try:
            # Use semantic engine to find similar articles
            results = self.semantic_engine.semantic_search(
                query=source_content,
                n_results=n_recommendations + 10,  # Get extra to filter
                similarity_threshold=similarity_threshold
            )
            
            # Filter out excluded articles
            if exclude_ids:
                results = [r for r in results if r.get('id') not in exclude_ids]
            
            # Limit to requested number
            results = results[:n_recommendations]
            
            # Add recommendation metadata
            for result in results:
                result['recommendation_type'] = 'content_based'
                result['recommendation_reason'] = self._generate_recommendation_reason(
                    source_content, 
                    result
                )
                result['recommendation_score'] = self._calculate_recommendation_score(result)
            
            self.logger.info(f"✅ Generated {len(results)} content-based recommendations")
            return results
            
        except Exception as e:
            self.logger.error(f"❌ Recommendation generation failed: {e}")
            return []
    
    def get_trending_recommendations(
        self, 
        category: Optional[str] = None,
        n_recommendations: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get trending/popular article recommendations.
        
        Simulates trending content by combining:
        - Article word count (longer = more comprehensive)
        - Category popularity
        - Simulated engagement metrics
        
        In production, this would use real metrics (views, clicks, time spent).
        
        Args:
            category: Filter by category (None = all categories)
            n_recommendations: Number of trending articles
        
        Returns:
            List of trending articles with recommendation metadata
        """
        self.logger.info(f"📈 Getting trending recommendations (category={category})")
        
        try:
            # Get all articles from semantic engine
            all_articles = self._get_all_indexed_articles()
            
            # Filter by category if specified
            if category and category.lower() != 'all':
                all_articles = [a for a in all_articles 
                               if a.get('category', '').lower() == category.lower()]
            
            # Calculate "trending score" (simulated popularity)
            for article in all_articles:
                trending_score = self._calculate_trending_score(article)
                article['trending_score'] = trending_score
                article['recommendation_type'] = 'trending'
                article['recommendation_reason'] = f"Popular in {article.get('category', 'Finance')}"
            
            # Sort by trending score and take top N
            trending = sorted(all_articles, 
                            key=lambda x: x.get('trending_score', 0), 
                            reverse=True)[:n_recommendations]
            
            self.logger.info(f"✅ Retrieved {len(trending)} trending articles")
            return trending
            
        except Exception as e:
            self.logger.error(f"❌ Trending recommendations failed: {e}")
            return []
    
    def get_category_recommendations(
        self,
        categories: List[str],
        n_per_category: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Get recommendations based on user's category interests.
        
        For each category, find the most relevant articles.
        Useful for personalized recommendations without explicit content.
        
        Args:
            categories: List of financial categories of interest
            n_per_category: Number of articles per category
        
        Returns:
            List of recommended articles across all categories
        """
        self.logger.info(f"🎯 Getting category-based recommendations: {categories}")
        
        all_recommendations = []
        
        for category in categories:
            try:
                # Search using category as query
                results = self.semantic_engine.semantic_search(
                    query=category,
                    n_results=n_per_category,
                    filter_category=category if category != 'All' else None
                )
                
                for result in results:
                    result['recommendation_type'] = 'category_based'
                    result['recommendation_reason'] = f"Matches your interest in {category}"
                    result['source_category'] = category
                
                all_recommendations.extend(results)
                
            except Exception as e:
                self.logger.error(f"❌ Category recommendation failed for {category}: {e}")
        
        # Remove duplicates (same article recommended for multiple categories)
        unique_recommendations = self._deduplicate_recommendations(all_recommendations)
        
        self.logger.info(f"✅ Generated {len(unique_recommendations)} category-based recommendations")
        return unique_recommendations
    
    def get_diversified_recommendations(
        self,
        n_recommendations: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get a diverse set of recommendations across different categories.
        
        Ensures user sees variety of financial topics, not just similar content.
        Good for homepage/discovery experience.
        
        Args:
            n_recommendations: Total number of diverse recommendations
        
        Returns:
            List of articles diversified across categories
        """
        self.logger.info(f"🌈 Getting diversified recommendations (n={n_recommendations})")
        
        try:
            all_articles = self._get_all_indexed_articles()
            
            # Group by category
            by_category = defaultdict(list)
            for article in all_articles:
                category = article.get('category', 'General')
                by_category[category].append(article)
            
            # Take articles from each category round-robin style
            diversified = []
            categories = list(by_category.keys())
            category_idx = 0
            
            while len(diversified) < n_recommendations and any(by_category.values()):
                category = categories[category_idx % len(categories)]
                if by_category[category]:
                    article = by_category[category].pop(0)
                    article['recommendation_type'] = 'diversified'
                    article['recommendation_reason'] = f"Explore {category} topics"
                    diversified.append(article)
                category_idx += 1
            
            self.logger.info(f"✅ Generated {len(diversified)} diversified recommendations")
            return diversified
            
        except Exception as e:
            self.logger.error(f"❌ Diversified recommendations failed: {e}")
            return []
    
    # ==================== HELPER METHODS ====================
    
    def _generate_recommendation_reason(
        self, 
        source_content: str, 
        recommended_article: Dict
    ) -> str:
        """
        Generate human-readable explanation for why article was recommended.
        
        Analyzes source content and recommended article to create meaningful reason.
        """
        # Extract main topics from source content
        source_topics = self._extract_financial_topics(source_content)
        
        # Get article category and title
        category = recommended_article.get('category', 'Finance')
        title_lower = recommended_article.get('title', '').lower()
        
        # Check for topic overlap
        overlapping_topics = [topic for topic in source_topics 
                             if topic.lower() in title_lower]
        
        if overlapping_topics:
            main_topic = overlapping_topics[0].title()
            return f"Related content about {main_topic}"
        elif source_topics:
            return f"Complements your interest in {source_topics[0].title()}"
        else:
            return f"Similar concepts in {category}"
    
    def _extract_financial_topics(self, text: str) -> List[str]:
        """Extract main financial topics from text."""
        text_lower = text.lower()
        found_topics = []
        
        for topic, keywords in self.financial_topics.items():
            if topic in text_lower or any(kw in text_lower for kw in keywords):
                found_topics.append(topic)
        
        return found_topics[:3]  # Return top 3 topics
    
    def _calculate_recommendation_score(self, article: Dict) -> float:
        """
        Calculate overall recommendation score.
        
        Combines similarity score with other factors like content quality.
        """
        base_score = article.get('similarity_score', 0.5)
        
        # Boost for longer, more comprehensive articles
        word_count = article.get('word_count', 0)
        length_bonus = min(0.1, word_count / 2000)
        
        # Boost for articles with summaries (indicates quality)
        summary_bonus = 0.05 if article.get('summary') else 0
        
        total_score = base_score + length_bonus + summary_bonus
        return min(1.0, total_score)
    
    def _calculate_trending_score(self, article: Dict) -> float:
        """
        Calculate simulated trending score.
        
        In production, this would use real metrics (views, engagement, recency).
        For demo, we simulate based on content characteristics.
        """
        # Base score from word count (comprehensive articles trend more)
        word_count = article.get('word_count', 0)
        base_score = min(100, word_count / 10)
        
        # Random engagement factor (simulates views/clicks)
        engagement_factor = random.randint(50, 150)
        
        # Category popularity (some categories naturally trend more)
        category = article.get('category', '')
        category_boost = {
            'Cryptocurrency': 30,
            'Stock Market': 25,
            'Investment': 20,
            'Trading': 20
        }.get(category, 10)
        
        trending_score = base_score + engagement_factor + category_boost
        return trending_score
    
    def _get_all_indexed_articles(self) -> List[Dict[str, Any]]:
        """
        Get all articles currently indexed in the system.
        
        Uses ChromaDB collection.get() to retrieve all documents directly.
        """
        try:
            # Get collection count
            count = self.semantic_engine.collection.count()
            
            if count == 0:
                self.logger.warning("⚠️ No articles in collection")
                return []
            
            # Get all articles from ChromaDB directly
            results = self.semantic_engine.collection.get(
                limit=count,  # Get all
                include=['metadatas', 'documents']
            )
            
            # Convert to article format
            all_articles = []
            if results and 'ids' in results:
                for i in range(len(results['ids'])):
                    article = {
                        'id': results['ids'][i],
                        'title': results['metadatas'][i].get('title', 'Unknown'),
                        'url': results['metadatas'][i].get('url', ''),
                        'category': results['metadatas'][i].get('category', 'General'),
                        'word_count': results['metadatas'][i].get('word_count', 0),
                        'author': results['metadatas'][i].get('author', 'Unknown'),
                        'tags': results['metadatas'][i].get('tags', '').split(','),
                        'excerpt': results['documents'][i][:300] + '...' if len(results['documents'][i]) > 300 else results['documents'][i]
                    }
                    all_articles.append(article)
            
            self.logger.info(f"✅ Retrieved {len(all_articles)} articles from collection")
            return all_articles
            
        except Exception as e:
            self.logger.error(f"❌ Failed to get all articles: {e}")
            return []
    
    def _deduplicate_recommendations(
        self, 
        recommendations: List[Dict]
    ) -> List[Dict]:
        """Remove duplicate articles from recommendation list."""
        seen_ids = set()
        unique = []
        
        for rec in recommendations:
            article_id = rec.get('id')
            if article_id and article_id not in seen_ids:
                seen_ids.add(article_id)
                unique.append(rec)
        
        return unique
    
    def get_recommendation_statistics(self) -> Dict[str, Any]:
        """Get statistics about recommendation system performance."""
        try:
            semantic_stats = self.semantic_engine.get_statistics()
            
            return {
                'total_articles_indexed': semantic_stats.get('total_documents', 0),
                'categories_available': len(semantic_stats.get('categories', {})),
                'recommendation_types': [
                    'content_based',
                    'trending',
                    'category_based',
                    'diversified'
                ],
                'ai_model': 'Sentence-BERT (all-MiniLM-L6-v2)',
                'embedding_dimensions': 384,
                'recommendation_engine_status': 'operational'
            }
        except Exception as e:
            self.logger.error(f"❌ Failed to get statistics: {e}")
            return {}
