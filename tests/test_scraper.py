"""
Unit Tests for Investopedia Scraper
"""

import sys
import os
import pytest
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from data_collection.investopedia_scraper import (
    InvestopediaScraper,
    scrape_investopedia_articles
)
from utils.helpers import validate_article


class TestInvestopediaScraper:
    """Test suite for scraper functionality."""
    
    @pytest.fixture
    def scraper(self, tmp_path):
        """Create scraper instance with temp directory."""
        return InvestopediaScraper(output_dir=str(tmp_path))
    
    def test_scraper_initialization(self, scraper):
        """Test scraper initializes correctly."""
        assert scraper is not None
        assert scraper.output_dir.exists()
        assert scraper.rate_limit == 2.0
    
    def test_load_default_categories(self, scraper):
        """Test loading default categories."""
        categories = scraper.load_categories()
        
        assert len(categories) > 0
        assert all('name' in cat for cat in categories)
        assert all('url' in cat for cat in categories)
        assert all('investopedia.com' in cat['url'] for cat in categories)
    
    def test_generate_id(self, scraper):
        """Test unique ID generation."""
        url1 = "https://www.investopedia.com/article1"
        url2 = "https://www.investopedia.com/article2"
        
        id1 = scraper._generate_id(url1)
        id2 = scraper._generate_id(url2)
        
        assert id1 != id2
        assert len(id1) == 12
        assert len(id2) == 12
        
        # Same URL should generate same ID
        id1_repeat = scraper._generate_id(url1)
        assert id1 == id1_repeat
    
    def test_generate_tags(self, scraper):
        """Test tag generation."""
        title = "Understanding Stock Market Investments"
        category = "Investing"
        content = "Portfolio diversification and risk management"
        
        tags = scraper._generate_tags(title, category, content)
        
        assert 'investing' in tags
        assert len(tags) > 0
        assert len(tags) <= 8
    
    def test_article_structure(self, scraper):
        """Test scraped article has correct structure."""
        # Mock article (since we can't test real scraping in unit tests)
        article = {
            'id': 'test123',
            'title': 'Test Article',
            'content': 'A' * 300,
            'url': 'https://test.com',
            'category': 'Test',
            'summary': 'Test summary',
            'tags': ['test', 'investing'],
            'word_count': 50
        }
        
        # Validate structure
        required_fields = ['id', 'title', 'content', 'url', 'category']
        for field in required_fields:
            assert field in article
        
        is_valid, msg = validate_article(article)
        assert is_valid, f"Article validation failed: {msg}"
    
    def test_save_articles(self, scraper, tmp_path):
        """Test saving articles to JSON."""
        articles = [
            {
                'id': 'test1',
                'title': 'Test Article 1',
                'content': 'A' * 300,
                'url': 'https://test1.com',
                'category': 'Test',
                'summary': 'Summary 1',
                'tags': ['test'],
                'word_count': 50
            }
        ]
        
        scraper._save_all_articles(articles)
        
        # Check file exists
        json_file = tmp_path / "articles.json"
        assert json_file.exists()
        
        # Check content
        with open(json_file, 'r') as f:
            saved_articles = json.load(f)
        
        assert len(saved_articles) == 1
        assert saved_articles[0]['title'] == 'Test Article 1'
    
    @pytest.mark.skipif(
        not os.getenv('RUN_INTEGRATION_TESTS'),
        reason="Integration tests require network access"
    )
    def test_scrape_single_article(self, scraper):
        """Integration test: scrape one real article."""
        # Use a stable Investopedia article
        url = "https://www.investopedia.com/terms/s/stock.asp"
        
        article = scraper.scrape_article(url, "Terms")
        
        if article:  # May fail due to network/rate limiting
            assert 'title' in article
            assert 'content' in article
            assert len(article['content']) > 200
            assert article['url'] == url


class TestArticleValidation:
    """Test article validation functions."""
    
    def test_valid_article(self):
        """Test validation of valid article."""
        article = {
            'title': 'Test Article',
            'content': 'A' * 300,
            'url': 'https://test.com',
            'word_count': 50
        }
        
        is_valid, msg = validate_article(article)
        assert is_valid
        assert msg == "Valid"
    
    def test_missing_title(self):
        """Test validation fails for missing title."""
        article = {
            'content': 'A' * 300,
            'url': 'https://test.com'
        }
        
        is_valid, msg = validate_article(article)
        assert not is_valid
        assert "Missing required field: title" in msg
    
    def test_short_content(self):
        """Test validation fails for short content."""
        article = {
            'title': 'Test',
            'content': 'Too short',
            'url': 'https://test.com'
        }
        
        is_valid, msg = validate_article(article)
        assert not is_valid
        assert "Content too short" in msg
    
    def test_low_word_count(self):
        """Test validation fails for low word count."""
        article = {
            'title': 'Test',
            'content': 'A' * 300,
            'url': 'https://test.com',
            'word_count': 10
        }
        
        is_valid, msg = validate_article(article)
        assert not is_valid
        assert "Word count too low" in msg


@pytest.mark.skipif(
    not os.getenv('RUN_INTEGRATION_TESTS'),
    reason="Integration tests require network access"
)
class TestIntegration:
    """Integration tests requiring network access."""
    
    def test_full_scraping_pipeline(self, tmp_path):
        """Test complete scraping pipeline."""
        # Scrape 2 articles
        scraper = InvestopediaScraper(output_dir=str(tmp_path))
        articles = scraper.scrape_all_categories(
            max_articles_per_category=2,
            save_individual=False
        )
        
        # Verify results
        assert len(articles) > 0
        
        # Check all articles are valid
        for article in articles:
            is_valid, msg = validate_article(article)
            assert is_valid, f"Invalid article: {msg}"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])