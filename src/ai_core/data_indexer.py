"""
Data Indexer - Bridge Scraper to AI Engine (COMPLETE)
"""

import os
import json
import logging
from typing import List, Dict, Optional
from pathlib import Path
from datetime import datetime

from .semantic_engine import SemanticEngine


class DataIndexer:
    """Indexes scraped articles into semantic search engine."""
    
    def __init__(
        self,
        raw_data_dir: str = "data/raw",
        processed_data_dir: str = "data/processed",
        semantic_engine: Optional[SemanticEngine] = None
    ):
        self.raw_data_dir = raw_data_dir
        self.processed_data_dir = processed_data_dir
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        if semantic_engine is None:
            self.engine = SemanticEngine()
        else:
            self.engine = semantic_engine
        
        self.stats = {
            'total_files': 0,
            'valid_articles': 0,
            'invalid_articles': 0,
            'indexed_articles': 0
        }
    
    def load_articles_from_directory(self, directory: str = None) -> List[Dict]:
        """Load all JSON articles from directory."""
        if directory is None:
            directory = self.raw_data_dir
        
        self.logger.info(f"Loading articles from: {directory}")
        articles = []
        
        if not os.path.exists(directory):
            self.logger.error(f"Directory not found: {directory}")
            return articles
        
        json_files = list(Path(directory).glob("*.json"))
        self.stats['total_files'] = len(json_files)
        
        for json_file in json_files:
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                    # Handle both single article and list of articles
                    if isinstance(data, list):
                        articles.extend(data)
                    else:
                        articles.append(data)
                        
            except Exception as e:
                self.logger.error(f"Error loading {json_file}: {e}")
        
        self.logger.info(f"✅ Loaded {len(articles)} articles")
        return articles
    
    def validate_and_clean_articles(self, articles: List[Dict]) -> List[Dict]:
        """Validate and clean articles."""
        cleaned = []
        
        for i, article in enumerate(articles):
            # Basic validation
            if not article.get('title') or not article.get('content'):
                self.logger.warning(f"Article {i} missing title or content")
                self.stats['invalid_articles'] += 1
                continue
            
            # Ensure required fields
            if not article.get('id'):
                article['id'] = f"article_{i}_{int(datetime.now().timestamp())}"
            
            if not article.get('category'):
                article['category'] = 'General'
            
            if not article.get('word_count'):
                article['word_count'] = len(article.get('content', '').split())
            
            if not article.get('tags'):
                article['tags'] = []
            
            # Word count check
            if article['word_count'] < 50:
                self.logger.warning(f"Article {i} too short")
                self.stats['invalid_articles'] += 1
                continue
            
            cleaned.append(article)
            self.stats['valid_articles'] += 1
        
        self.logger.info(f"✅ Validated {len(cleaned)}/{len(articles)} articles")
        return cleaned
    
    def index_all_articles(
        self,
        articles: Optional[List[Dict]] = None,
        batch_size: int = 32,
        clear_existing: bool = False
    ) -> Dict:
        """Index all articles into semantic engine."""
        start_time = datetime.now()
        
        self.logger.info("="*60)
        self.logger.info("STARTING INDEXING PIPELINE")
        self.logger.info("="*60)
        
        # Load articles if not provided
        if articles is None:
            articles = self.load_articles_from_directory()
        else:
            self.stats['total_files'] = len(articles)
        
        if not articles:
            self.logger.error("❌ No articles to index")
            return self.stats
        
        # Validate and clean
        cleaned_articles = self.validate_and_clean_articles(articles)
        
        if not cleaned_articles:
            self.logger.error("❌ No valid articles")
            return self.stats
        
        # Index
        indexed_count = self.engine.index_articles(
            cleaned_articles,
            batch_size=batch_size,
            clear_existing=clear_existing
        )
        
        self.stats['indexed_articles'] = indexed_count
        
        duration = (datetime.now() - start_time).total_seconds()
        
        self.logger.info("\n" + "="*60)
        self.logger.info("INDEXING COMPLETED")
        self.logger.info("="*60)
        self.logger.info(f"Total files: {self.stats['total_files']}")
        self.logger.info(f"Valid articles: {self.stats['valid_articles']}")
        self.logger.info(f"Indexed: {self.stats['indexed_articles']}")
        self.logger.info(f"Duration: {duration:.2f}s")
        
        self._save_report()
        return self.stats
    
    def _save_report(self):
        """Save indexing report."""
        try:
            report_path = Path(self.processed_data_dir) / f"indexing_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            report_path.parent.mkdir(parents=True, exist_ok=True)
            
            report = {
                'timestamp': datetime.now().isoformat(),
                'statistics': self.stats,
                'engine_info': self.engine.get_statistics()
            }
            
            with open(report_path, 'w') as f:
                json.dump(report, f, indent=2)
            
            self.logger.info(f"📊 Report saved: {report_path}")
        except Exception as e:
            self.logger.error(f"Failed to save report: {e}")


def quick_index_from_scraper(
    raw_data_dir: str = "data/raw",
    clear_existing: bool = False
) -> Dict:
    """Quick function to index scraped articles."""
    print("🚀 Quick Indexing Pipeline")
    print("="*60)
    
    indexer = DataIndexer(raw_data_dir=raw_data_dir)
    stats = indexer.index_all_articles(clear_existing=clear_existing)
    
    print(f"\n✅ Indexing complete: {stats['indexed_articles']} articles")
    return stats


if __name__ == "__main__":
    quick_index_from_scraper(clear_existing=True)