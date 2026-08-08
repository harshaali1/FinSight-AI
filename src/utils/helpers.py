"""
Production Utilities for FinSight AI
Supports scraper, indexer, and API components
"""

import os
import json
import logging
import re
from typing import Dict, List, Optional, Any
from pathlib import Path
from datetime import datetime


def setup_logging(log_file: str = "logs/finsight.log", level: str = "INFO") -> logging.Logger:
    """Configure logging for the application."""
    Path("logs").mkdir(exist_ok=True)
    
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger(__name__)


def clean_text(text: str, remove_extra_spaces: bool = True) -> str:
    """
    Clean text for AI processing.
    
    Args:
        text: Input text
        remove_extra_spaces: Remove multiple spaces
    
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Remove HTML entities
    text = re.sub(r'&[a-z]+;', ' ', text)
    
    # Remove URLs
    text = re.sub(r'http[s]?://\S+', '', text)
    
    # Remove special characters but keep punctuation
    text = re.sub(r'[^\w\s.,!?;:()\-\']', ' ', text)
    
    # Remove extra spaces
    if remove_extra_spaces:
        text = re.sub(r'\s+', ' ', text)
    
    return text.strip()


def validate_article_data(article: Dict) -> List[str]:
    """
    Validate article data before indexing.
    
    Returns list of validation errors (empty if valid).
    """
    errors = []
    
    # Required fields
    required = ['url', 'title', 'content']
    for field in required:
        if not article.get(field):
            errors.append(f"Missing required field: {field}")
    
    # Content length check
    content = article.get('content', '')
    if len(content) < 100:
        errors.append(f"Content too short: {len(content)} chars")
    
    # Word count check
    word_count = article.get('word_count', 0)
    if word_count < 50:
        errors.append(f"Word count too low: {word_count}")
    
    # URL format check
    url = article.get('url', '')
    if url and not url.startswith('http'):
        errors.append(f"Invalid URL format: {url}")
    
    return errors


class DataValidator:
    """Advanced data validation for scraped articles."""
    
    def __init__(self):
        self.validation_rules = {
            'url': self._validate_url,
            'title': self._validate_title,
            'content': self._validate_content,
            'word_count': self._validate_word_count
        }
    
    def validate_article(self, article: Dict) -> Dict[str, Any]:
        """
        Comprehensive article validation.
        
        Returns:
            {
                'is_valid': bool,
                'errors': List[str],
                'warnings': List[str],
                'score': float
            }
        """
        result = {
            'is_valid': True,
            'errors': [],
            'warnings': [],
            'score': 0
        }
        
        max_score = len(self.validation_rules)
        
        for field, validator in self.validation_rules.items():
            try:
                field_result = validator(article.get(field))
                
                if field_result['is_valid']:
                    result['score'] += 1
                else:
                    result['is_valid'] = False
                    result['errors'].extend(field_result['errors'])
                
                result['warnings'].extend(field_result['warnings'])
            
            except Exception as e:
                result['errors'].append(f"Validation error for {field}: {e}")
                result['is_valid'] = False
        
        result['score_percentage'] = (result['score'] / max_score) * 100
        
        return result
    
    def _validate_url(self, url: Any) -> Dict:
        """Validate URL field."""
        result = {'is_valid': True, 'errors': [], 'warnings': []}
        
        if not url:
            result['is_valid'] = False
            result['errors'].append("URL is missing")
            return result
        
        if not isinstance(url, str):
            result['is_valid'] = False
            result['errors'].append("URL must be string")
            return result
        
        if not url.startswith(('http://', 'https://')):
            result['is_valid'] = False
            result['errors'].append("URL must start with http:// or https://")
        
        return result
    
    def _validate_title(self, title: Any) -> Dict:
        """Validate title field."""
        result = {'is_valid': True, 'errors': [], 'warnings': []}
        
        if not title:
            result['is_valid'] = False
            result['errors'].append("Title is missing")
            return result
        
        if len(title) < 10:
            result['warnings'].append("Title seems short")
        
        return result
    
    def _validate_content(self, content: Any) -> Dict:
        """Validate content field."""
        result = {'is_valid': True, 'errors': [], 'warnings': []}
        
        if not content:
            result['is_valid'] = False
            result['errors'].append("Content is missing")
            return result
        
        if len(content) < 100:
            result['is_valid'] = False
            result['errors'].append("Content too short")
        
        return result
    
    def _validate_word_count(self, word_count: Any) -> Dict:
        """Validate word count."""
        result = {'is_valid': True, 'errors': [], 'warnings': []}
        
        if word_count and word_count < 50:
            result['warnings'].append("Low word count")
        
        return result


def print_banner(text: str, char: str = "=", width: int = 60) -> None:
    """Print formatted banner for console output."""
    print("\n" + char * width)
    print(f"{text:^{width}}")
    print(char * width + "\n")


def format_timestamp(dt: datetime = None) -> str:
    """Format timestamp for display."""
    if dt is None:
        dt = datetime.now()
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def load_json_file(filepath: str) -> List[Dict]:
    """Load JSON file and return as list of articles."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            # Handle both single dict and list of dicts
            if isinstance(data, list):
                return data
            else:
                return [data]
    except Exception as e:
        logging.error(f"Error loading {filepath}: {e}")
        return []


def load_json(filepath: str) -> Optional[Dict]:
    """Load JSON file with error handling."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logging.error(f"Error loading {filepath}: {e}")
        return None


def save_json(data: Any, filepath: str, indent: int = 2) -> bool:
    """Save data to JSON file."""
    try:
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=indent, ensure_ascii=False)
        
        return True
    except Exception as e:
        logging.error(f"Error saving to {filepath}: {e}")
        return False


def load_all_articles(data_dir: str = "data/raw") -> List[Dict]:
    """Load all article JSON files from directory."""
    articles = []
    
    if not os.path.exists(data_dir):
        logging.error(f"Directory not found: {data_dir}")
        return articles
    
    for filename in Path(data_dir).glob("*.json"):
        try:
            article = load_json(str(filename))
            if article:
                articles.append(article)
        except Exception as e:
            logging.error(f"Error loading {filename}: {e}")
    
    logging.info(f"Loaded {len(articles)} articles from {data_dir}")
    return articles


def create_project_structure() -> bool:
    """Create required project directories."""
    dirs = [
        "data/raw",
        "data/processed",
        "data/chroma_db",
        "logs",
        "src/ai_core",
        "src/data_collection",
        "src/utils",
        "app"
    ]
    
    try:
        for dir_path in dirs:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
        
        logging.info("✅ Project structure created")
        return True
    except Exception as e:
        logging.error(f"Error creating structure: {e}")
        return False


def get_stats_summary(articles: List[Dict]) -> Dict:
    """Generate statistics summary for articles."""
    if not articles:
        return {}
    
    total_words = sum(a.get('word_count', 0) for a in articles)
    categories = {}
    
    for article in articles:
        cat = article.get('category', 'Unknown')
        categories[cat] = categories.get(cat, 0) + 1
    
    return {
        'total_articles': len(articles),
        'total_words': total_words,
        'average_words': total_words / len(articles),
        'categories': categories,
        'generated_at': datetime.now().isoformat()
    }


def check_dependencies() -> Dict[str, bool]:
    """Check if required packages are installed."""
    required = [
        'sentence_transformers',
        'chromadb',
        'torch',
        'fastapi',
        'streamlit',
        'beautifulsoup4'
    ]
    
    results = {}
    
    for package in required:
        try:
            __import__(package)
            results[package] = True
        except ImportError:
            results[package] = False
    
    return results


def verify_system_ready() -> Dict[str, Any]:
    """Verify system is ready to run."""
    checks = {
        'dependencies': check_dependencies(),
        'data_dir_exists': os.path.exists('data/raw'),
        'has_scraped_data': len(list(Path('data/raw').glob('*.json'))) > 0 if os.path.exists('data/raw') else False,
        'chroma_db_exists': os.path.exists('data/chroma_db')
    }
    
    all_deps = all(checks['dependencies'].values())
    
    checks['ready_to_run'] = (
        all_deps and 
        checks['data_dir_exists'] and 
        checks['has_scraped_data']
    )
    
    return checks


if __name__ == "__main__":
    # Test utilities
    logger = setup_logging()
    
    # Test validation
    validator = DataValidator()
    test_article = {
        'url': 'https://www.investopedia.com/test',
        'title': 'Test Article',
        'content': 'This is test content' * 10,
        'word_count': 50
    }
    
    result = validator.validate_article(test_article)
    print(f"Validation: {result}")
    
    # Check system
    system_check = verify_system_ready()
    print(f"\nSystem Check: {system_check}")