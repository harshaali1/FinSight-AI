"""
FinSight AI - RECOMMENDATION SYSTEM Frontend
A PROPER recommendation interface (NOT a search engine)

This is a RECOMMENDATION SYSTEM that:
1. Recommends similar articles based on content you provide
2. Shows trending/popular financial articles  
3. Provides diversified content discovery
4. Uses AI to understand financial relationships

ARCHITECTURE: Recommendation-first, Search-second
"""

import streamlit as st
import sys
import os
import json
from pathlib import Path
from typing import List, Dict

# Add parent directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.ai_core.semantic_engine import SemanticEngine
from src.ai_core.recommendation_engine import RecommendationEngine
from src.data_collection.news_api import FinancialNewsAPI, fetch_and_merge_news

# Page configuration
st.set_page_config(
    page_title="FinSight AI - Financial Recommendations",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .recommendation-card {
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #1f77b4;
        background-color: #f8f9fa;
        margin-bottom: 1rem;
    }
    .trending-badge {
        background-color: #ff4b4b;
        color: white;
        padding: 0.3rem 0.6rem;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: bold;
    }
    .score-high {
        color: #28a745;
        font-weight: bold;
    }
    .score-medium {
        color: #ffc107;
        font-weight: bold;
    }
    .score-low {
        color: #6c757d;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'engines_loaded' not in st.session_state:
    with st.spinner("Loading AI Recommendation Engine... (10-20 seconds)"):
        try:
            # Initialize semantic engine
            semantic_engine = SemanticEngine(
                model_name="all-MiniLM-L6-v2",
                chroma_persist_dir="data/chroma_db"
            )
            
            # Initialize recommendation engine
            recommendation_engine = RecommendationEngine(semantic_engine)
            
            # Load articles and fetch trending news
            data_file = Path("data/raw/articles.json")
            articles = []
            
            if data_file.exists():
                with open(data_file, 'r') as f:
                    articles = json.load(f)
            
            # Fetch live trending news and merge
            st.info("Fetching live trending financial news...")
            try:
                news_api = FinancialNewsAPI()
                trending_news = news_api.get_trending_news(max_articles=15)
                all_content = articles + trending_news
                st.success(f"Loaded {len(articles)} articles + {len(trending_news)} live news")
            except Exception as e:
                st.warning(f"⚠️ Could not fetch live news: {e}. Using local articles only.")
                all_content = articles
            
            # Index all content (clear existing to avoid duplicates)
            st.info(f"Indexing {len(all_content)} articles...")
            semantic_engine.index_articles(all_content, clear_existing=True)
            
            st.session_state.semantic_engine = semantic_engine
            st.session_state.rec_engine = recommendation_engine
            st.session_state.engines_loaded = True
            
        except Exception as e:
            st.error(f" Failed to load engines: {e}")
            st.session_state.engines_loaded = False
            st.stop()

# Main application
def main():
    # Header
    st.title(" FinSight AI - Financial Content Recommendations")
    st.markdown("**AI-Powered Content Discovery for Financial Professionals**")
    st.markdown("---")
    
    # Sidebar - System Info
    with st.sidebar:
        st.header(" System Info")
        
        if st.session_state.engines_loaded:
            stats = st.session_state.rec_engine.get_recommendation_statistics()
            
            st.metric("Articles Indexed", stats.get('total_articles_indexed', 0))
            st.metric("Categories", stats.get('categories_available', 0))
            st.metric("AI Model", "Sentence-BERT")
            st.metric("Dimensions", "384")
            
            st.markdown("---")
            st.markdown("**Recommendation Types:**")
            st.markdown("-  Content-Based")
            st.markdown("-  Trending")
            st.markdown("-  Diversified")
            st.markdown("-  Semantic Search")
        
        st.markdown("---")
        st.info("💡 **Tip:** This is a recommendation system, not a search engine. We suggest content based on AI analysis.")
    
    # Main Tabs - RECOMMENDATION FIRST
    tab1, tab2, tab3, tab4 = st.tabs([
        " Content-Based Recommendations",
        " Trending Articles", 
        " Discover Content",
        " Advanced Search"
    ])
    
    # TAB 1: Content-Based Recommendations (PRIMARY FEATURE)
    with tab1:
        st.header(" Get Personalized Recommendations")
        st.markdown("""
        **How it works:** Paste financial content below, and our AI will recommend 
        similar articles using semantic understanding (not keyword matching).
        """)
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            user_content = st.text_area(
                "Your Financial Content:",
                height=200,
                placeholder="""Example: "Portfolio diversification is a risk management strategy that mixes a wide variety of investments within a portfolio. The rationale behind this technique is that a portfolio constructed of different kinds of assets will, on average, yield higher long-term returns and lower the risk of any individual holding or security."
                
Try pasting:
- An article excerpt you're reading
- Your research notes
- A financial concept you want to learn more about
                """,
                help="The AI will analyze this content semantically and recommend related articles"
            )
            
            n_recommendations = st.slider(
                "Number of recommendations:",
                min_value=3,
                max_value=15,
                value=8,
                help="More recommendations = broader discovery"
            )
        
        with col2:
            st.markdown("### Quick Examples")
            if st.button(" Portfolio Management", use_container_width=True):
                user_content = "Portfolio diversification strategies for managing investment risk across asset classes"
                st.rerun()
            if st.button(" Cryptocurrency", use_container_width=True):
                user_content = "Bitcoin and blockchain technology in digital currency investment"
                st.rerun()
            if st.button(" Risk Management", use_container_width=True):
                user_content = "Financial risk assessment and hedging strategies in volatile markets"
                st.rerun()
        
        if st.button(" Get Recommendations", type="primary", use_container_width=True):
            if user_content.strip():
                with st.spinner(" AI is analyzing your content and finding recommendations..."):
                    recommendations = st.session_state.rec_engine.recommend_similar_articles(
                        source_content=user_content,
                        n_recommendations=n_recommendations,
                        similarity_threshold=0.0
                    )
                    
                    if recommendations:
                        st.success(f" Found {len(recommendations)} relevant recommendations")
                        st.markdown("---")
                        display_recommendations(recommendations, show_reasoning=True)
                    else:
                        st.warning(" No recommendations found. Try different content or check if articles are indexed.")
            else:
                st.warning(" Please enter some financial content to get recommendations")
    
    # TAB 2: Trending Articles (SECOND FEATURE)
    with tab2:
        st.header(" Trending Financial Articles")
        st.markdown("**Popular content across financial categories**")
        
        n_trending = st.slider("Number of trending articles:", min_value=5, max_value=20, value=10, key="trending_slider")
        
        if st.button(" Load Trending Articles", type="primary", use_container_width=True):
            with st.spinner(" Loading trending content..."):
                # Always get ALL categories (no filtering - fixes category mismatch bug)
                trending = st.session_state.rec_engine.get_trending_recommendations(
                    category=None,  # Get all categories
                    n_recommendations=n_trending
                )
                
                if trending:
                    st.success(f" Loaded {len(trending)} trending articles")
                    st.markdown("---")
                    display_recommendations(trending, show_trending_badge=True)
                else:
                    st.warning(" No trending articles available. Try refreshing the page.")
    
    # TAB 3: Diversified Discovery (THIRD FEATURE)
    with tab3:
        st.header(" Discover Diverse Financial Content")
        st.markdown("**Explore a variety of financial topics - AI-curated for breadth**")
        
        n_diverse = st.slider("Number of articles:", 5, 20, 12)
        
        if st.button(" Get Diverse Recommendations", type="primary", use_container_width=True):
            with st.spinner(" Curating diverse content..."):
                diverse = st.session_state.rec_engine.get_diversified_recommendations(
                    n_recommendations=n_diverse
                )
                
                if diverse:
                    st.success(f" Curated {len(diverse)} diverse articles across categories")
                    st.markdown("---")
                    
                    # Group by category for display
                    by_category = {}
                    for article in diverse:
                        cat = article.get('category', 'General')
                        if cat not in by_category:
                            by_category[cat] = []
                        by_category[cat].append(article)
                    
                    for category, articles in by_category.items():
                        st.subheader(f" {category}")
                        display_recommendations(articles, compact=True)
                        st.markdown("---")
                else:
                    st.warning("No diverse content available")
    
    # TAB 4: Advanced Search (KEPT FOR COMPLETENESS)
    with tab4:
        st.header(" Advanced Semantic Search")
        st.markdown("**Direct search for specific queries (traditional search functionality)**")
        st.info(" This is semantic search, not recommendation. Use tabs 1-3 for AI recommendations.")
        
        search_query = st.text_input(
            "Search query:",
            placeholder="e.g., 'modern portfolio theory', 'cryptocurrency risks', 'technical analysis'"
        )
        
        col1, col2 = st.columns(2)
        with col1:
            n_results = st.slider("Number of results:", 3, 20, 10)
        with col2:
            min_similarity = st.slider("Minimum similarity:", 0.0, 1.0, 0.0, 0.1)
        
        if st.button(" Search", type="secondary"):
            if search_query.strip():
                with st.spinner("Searching..."):
                    results = st.session_state.semantic_engine.semantic_search(
                        query=search_query,
                        n_results=n_results,
                        similarity_threshold=min_similarity
                    )
                    
                    if results:
                        st.success(f"Found {len(results)} results")
                        st.markdown("---")
                        for i, result in enumerate(results, 1):
                            st.markdown(f"**{i}. {result['title']}**")
                            st.write(f"Category: {result['category']} | Similarity: {result['similarity_score']:.3f}")
                            st.write(result.get('excerpt', '')[:200] + '...')
                            st.markdown("---")
                    else:
                        st.warning("No results found")
            else:
                st.warning("Enter a search query")


def display_recommendations(
    recommendations: List[Dict], 
    show_reasoning: bool = False,
    show_trending_badge: bool = False,
    compact: bool = False
):
    """Display recommendations in a professional format."""
    
    for i, rec in enumerate(recommendations, 1):
        # Create container for each recommendation
        with st.container():
            if not compact:
                col1, col2 = st.columns([4, 1])
                
                with col1:
                    # Title with trending badge if applicable
                    title_html = f"**{i}. {rec['title']}**"
                    if show_trending_badge and rec.get('recommendation_type') == 'trending':
                        title_html += ' <span class="trending-badge">🔥 TRENDING</span>'
                    st.markdown(title_html, unsafe_allow_html=True)
                    
                    # Metadata
                    category = rec.get('category', 'N/A')
                    word_count = rec.get('word_count', 0)
                    st.markdown(f"*Category: {category} | Words: {word_count}*")
                    
                    # Recommendation reasoning
                    if show_reasoning and 'recommendation_reason' in rec:
                        st.markdown(f" *{rec['recommendation_reason']}*")
                    
                    # Excerpt
                    excerpt = rec.get('excerpt', rec.get('content', ''))[:250]
                    st.write(f"_{excerpt}..._")
                    
                    # Link
                    if rec.get('url'):
                        st.markdown(f"[Read Full Article]({rec['url']})")
                
                with col2:
                    # Similarity/Recommendation score
                    score = rec.get('similarity_score', rec.get('recommendation_score', 0))
                    
                    # Convert distance to percentage if negative
                    if score < 0:
                        score = max(0, 1 + score)  # Convert distance to similarity
                    
                    score_pct = score * 100
                    
                    # Color-code based on score
                    if score_pct > 70:
                        score_class = "score-high"
                        emoji = "🟢"
                    elif score_pct > 40:
                        score_class = "score-medium"
                        emoji = "🟡"
                    else:
                        score_class = "score-low"
                        emoji = "⚪"
                    
                    st.markdown(f'<p class="{score_class}">{emoji} {score_pct:.1f}% Match</p>', 
                              unsafe_allow_html=True)
                    
                    # Recommendation type
                    rec_type = rec.get('recommendation_type', 'content_based')
                    type_emoji = {
                        'content_based': '🎯',
                        'trending': '📈',
                        'diversified': '🌈',
                        'category_based': '📁'
                    }.get(rec_type, '🔍')
                    st.caption(f"{type_emoji} {rec_type.replace('_', ' ').title()}")
                
                st.markdown("---")
            else:
                # Compact display for diversified view
                st.markdown(f"**{i}. {rec['title']}** ({rec.get('similarity_score', 0):.2f})")
                if show_reasoning and 'recommendation_reason' in rec:
                    st.caption(f" {rec['recommendation_reason']}")


if __name__ == "__main__":
    if st.session_state.engines_loaded:
        main()
    else:
        st.error(" Failed to load AI engines. Please refresh the page.")
