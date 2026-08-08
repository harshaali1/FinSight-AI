"""
Streamlit Frontend for FinSight AI

Modern, interactive UI for semantic search of financial content.

Features:
- Real-time semantic search
- Visual similarity scores
- Category filtering
- Article comparison
- System statistics dashboard
"""

import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import sys
import os

# Add parent directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.ai_core.semantic_engine import SemanticEngine, SemanticAnalyzer

# Page configuration
st.set_page_config(
    page_title="FinSight AI - Semantic Search",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 0;
    }
    .sub-header {
        text-align: center;
        color: #666;
        font-size: 1.2rem;
        margin-bottom: 2rem;
    }
    .result-card {
        padding: 1.5rem;
        border-radius: 10px;
        border: 1px solid #e0e0e0;
        margin-bottom: 1rem;
        background-color: #f9f9f9;
    }
    .similarity-score {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2ecc71;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 8px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'search_history' not in st.session_state:
    st.session_state.search_history = []

if 'engine' not in st.session_state:
    with st.spinner("🔄 Initializing AI Engine..."):
        try:
            st.session_state.engine = SemanticEngine(
                model_name="all-MiniLM-L6-v2",
                chroma_persist_dir="data/chroma_db"
            )
            st.session_state.analyzer = SemanticAnalyzer(st.session_state.engine)
            st.session_state.engine_loaded = True
        except Exception as e:
            st.error(f"❌ Failed to load AI engine: {e}")
            st.session_state.engine_loaded = False


def format_similarity_score(score: float) -> str:
    """Format similarity score with color coding."""
    color = (
        "#27ae60" if score > 0.7 else
        "#f39c12" if score > 0.5 else
        "#e74c3c"
    )
    return f'<span style="color: {color}; font-weight: bold; font-size: 1.2rem;">{score:.2%}</span>'


def display_search_result(result: dict, index: int):
    """Display a single search result in a card format."""
    with st.container():
        col1, col2 = st.columns([4, 1])
        
        with col1:
            st.markdown(f"### {index}. {result['title']}")
            st.markdown(f"**Category:** {result['category']} | **Words:** {result['word_count']}")
            
            if result.get('tags'):
                tags = result['tags'][:5]  # Show first 5 tags
                tag_str = " ".join([f"`{tag}`" for tag in tags if tag])
                st.markdown(f"**Tags:** {tag_str}")
            
            st.markdown(f"_{result.get('excerpt', '')}_")
            st.markdown(f"🔗 [{result['url']}]({result['url']})")
        
        with col2:
            st.markdown("<div class='metric-card'>", unsafe_allow_html=True)
            st.markdown("**Relevance**")
            st.markdown(format_similarity_score(result['similarity_score']), unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)
        
        st.markdown("---")


def main():
    """Main application function."""
    
    # Header
    st.markdown('<h1 class="main-header">🔍 FinSight AI</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Semantic Search for Financial Content | Powered by Transformers & Vector Embeddings</p>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("## ⚙️ Settings")
        
        # Get categories if engine loaded
        categories = ["All Categories"]
        if st.session_state.engine_loaded:
            try:
                stats = st.session_state.engine.get_statistics()
                categories.extend(sorted(stats.get('categories', {}).keys()))
            except Exception as e:
                st.warning(f"Could not load categories: {e}")
        
        selected_category = st.selectbox(
            "Filter by Category",
            categories,
            help="Filter results by financial category"
        )
        
        n_results = st.slider(
            "Number of Results",
            min_value=5,
            max_value=20,
            value=10,
            step=1,
            help="Maximum number of search results to display"
        )
        
        similarity_threshold = st.slider(
            "Similarity Threshold",
            min_value=0.0,
            max_value=1.0,
            value=0.0,
            step=0.05,
            help="Minimum similarity score for results (0.0 = all results, 1.0 = only perfect matches)"
        )
        
        st.markdown("---")
        st.markdown("### 📊 System Info")
        