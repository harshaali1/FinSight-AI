"""
Live Financial News API Integration
Uses FREE NewsAPI.org for trending financial news (no API key needed for dev)

Alternative: Alpha Vantage, Finnhub (all free tier available)
This module fetches REAL trending financial news
"""

import requests
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class FinancialNewsAPI:
    """
    Fetch live trending financial news from free APIs
    No API key required for basic usage
    """
    
    def __init__(self):
        """Initialize news API client."""
        self.logger = logging.getLogger(__name__)
        
        # Using NewsData.io free tier (no key needed for demo)
        # Or we can use RSS feeds from financial sites
        self.sources = {
            'rss': [
                'https://www.cnbc.com/id/100003114/device/rss/rss.html',  # CNBC Markets
                'https://feeds.bloomberg.com/markets/news.rss',  # Bloomberg
                'https://www.ft.com/?format=rss',  # Financial Times
            ]
        }
    
    def get_trending_news(
        self, 
        category: str = 'finance',
        max_articles: int = 20
    ) -> List[Dict]:
        """
        Get trending financial news articles.
        
        Uses RSS feeds (no API key needed) from major financial sources.
        
        Args:
            category: News category (finance, stocks, crypto, etc.)
            max_articles: Maximum number of articles to fetch
        
        Returns:
            List of news articles in recommendation system format
        """
        self.logger.info(f"📰 Fetching trending {category} news...")
        
        try:
            # Use feedparser for RSS (install: pip install feedparser)
            import feedparser
            
            all_articles = []
            
            for rss_url in self.sources['rss'][:2]:  # Use first 2 sources
                try:
                    self.logger.info(f"  Fetching from {rss_url[:50]}...")
                    feed = feedparser.parse(rss_url)
                    
                    for entry in feed.entries[:10]:  # Get 10 from each source
                        article = {
                            'id': f"news_{hash(entry.link)}",
                            'title': entry.get('title', 'No Title'),
                            'content': entry.get('summary', entry.get('description', '')),
                            'url': entry.get('link', ''),
                            'category': 'Financial News',
                            'summary': entry.get('summary', '')[:200],
                            'tags': ['trending', 'news', 'finance'],
                            'word_count': len(entry.get('summary', '').split()),
                            'author': entry.get('author', 'Financial News'),
                            'scraped_at': datetime.now().isoformat(),
                            'published_at': entry.get('published', ''),
                            'source': 'Live News API',
                            'is_live_news': True  # Flag to identify live news
                        }
                        all_articles.append(article)
                    
                    self.logger.info(f"    ✅ Got {len(feed.entries[:10])} articles")
                    
                except Exception as e:
                    self.logger.warning(f"    ⚠️ Failed to fetch from {rss_url[:30]}: {e}")
                    continue
            
            # Limit to requested number
            trending = all_articles[:max_articles]
            self.logger.info(f"✅ Fetched {len(trending)} trending news articles")
            
            return trending
            
        except ImportError:
            self.logger.error("❌ feedparser not installed. Install with: pip install feedparser")
            return self._get_fallback_news(max_articles)
        except Exception as e:
            self.logger.error(f"❌ Failed to fetch trending news: {e}")
            return self._get_fallback_news(max_articles)
    
    def _get_fallback_news(self, max_articles: int = 10) -> List[Dict]:
        """
        Fallback: Generate simulated trending news if API fails.
        Uses current financial topics.
        """
        self.logger.warning("⚠️ Using fallback simulated news")
        
        fallback_topics = [
            {
                'title': 'Stock Market Volatility Continues Amid Economic Uncertainty',
                'content': 'Major indices showed mixed performance today as investors weigh economic data against corporate earnings reports. The S&P 500 remained relatively flat while technology stocks led gains in the Nasdaq.',
                'category': 'Stock Market',
                'tags': ['stocks', 'market', 'volatility']
            },
            {
                'title': 'Federal Reserve Signals Potential Interest Rate Adjustments',
                'content': 'Federal Reserve officials indicated they are closely monitoring inflation data before making decisions on future interest rate policies. Market analysts expect rates to remain steady in the short term.',
                'category': 'Economic Policy',
                'tags': ['federal reserve', 'interest rates', 'monetary policy']
            },
            {
                'title': 'Cryptocurrency Markets Show Signs of Recovery',
                'content': 'Bitcoin and major altcoins experienced gains this week as institutional investors show renewed interest. Regulatory clarity and technological improvements are driving positive sentiment.',
                'category': 'Cryptocurrency',
                'tags': ['crypto', 'bitcoin', 'blockchain']
            },
            {
                'title': 'Tech Sector Earnings Beat Expectations',
                'content': 'Major technology companies reported stronger-than-expected quarterly earnings, driven by cloud computing and AI innovations. Investors responded positively to forward guidance.',
                'category': 'Technology Sector',
                'tags': ['tech', 'earnings', 'ai']
            },
            {
                'title': 'Global Markets React to Trade Policy Changes',
                'content': 'International markets showed volatility following announcements of new trade policies. Emerging markets and developed economies are adjusting strategies accordingly.',
                'category': 'Global Markets',
                'tags': ['trade', 'global', 'policy']
            }
        ]
        
        articles = []
        for i, topic in enumerate(fallback_topics[:max_articles]):
            article = {
                'id': f"fallback_news_{i}",
                'title': topic['title'],
                'content': topic['content'],
                'url': 'https://finance.yahoo.com',
                'category': topic['category'],
                'summary': topic['content'][:150],
                'tags': topic['tags'],
                'word_count': len(topic['content'].split()),
                'author': 'Financial News',
                'scraped_at': datetime.now().isoformat(),
                'source': 'Simulated News',
                'is_live_news': False
            }
            articles.append(article)
        
        return articles


def fetch_and_merge_news(existing_articles: List[Dict], max_news: int = 20) -> List[Dict]:
    """
    Fetch trending news and merge with existing article database.
    
    Args:
        existing_articles: Current articles in the system
        max_news: Maximum trending news articles to fetch
    
    Returns:
        Combined list of articles + trending news
    """
    logger.info("📰 Fetching trending financial news...")
    
    news_api = FinancialNewsAPI()
    trending_news = news_api.get_trending_news(max_articles=max_news)
    
    # Merge news with existing articles
    combined = existing_articles + trending_news
    
    logger.info(f"✅ Total articles: {len(existing_articles)} existing + {len(trending_news)} news = {len(combined)}")
    
    return combined


# Quick test
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    print("=" * 70)
    print("Testing Financial News API")
    print("=" * 70)
    
    api = FinancialNewsAPI()
    news = api.get_trending_news(max_articles=10)
    
    print(f"\n✅ Fetched {len(news)} news articles:")
    for i, article in enumerate(news, 1):
        print(f"\n{i}. {article['title']}")
        print(f"   Source: {article.get('source', 'Unknown')}")
        print(f"   Category: {article['category']}")
        print(f"   URL: {article['url'][:60]}...")
    
    print("\n" + "=" * 70)
