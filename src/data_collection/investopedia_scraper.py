"""
Production Investopedia Scraper - VERIFIED WORKING
Outputs format compatible with SemanticEngine
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import re
from datetime import datetime
from pathlib import Path


def scrape_investopedia_articles(max_articles=10, max_articles_per_category=None, output_dir="data/raw"):
    """
    Scrape real Investopedia articles.
    
    Args:
        max_articles: Total max articles to scrape (default: 10)
        max_articles_per_category: Alias for max_articles (for compatibility)
        output_dir: Directory to save scraped articles (default: "data/raw")
    
    Returns: List[Dict] with format matching SemanticEngine requirements:
        - id: str
        - title: str
        - content: str
        - url: str
        - category: str
        - summary: str (optional)
        - tags: List[str]
        - word_count: int
        - scraped_at: str
    """
    
    # Handle both parameter names
    if max_articles_per_category is not None:
        max_articles = max_articles_per_category
    
    # Real Investopedia category URLs
    target_urls = [
        "https://www.investopedia.com/terms/p/portfolio.asp",
        "https://www.investopedia.com/terms/d/diversification.asp",
        "https://www.investopedia.com/terms/a/assetallocation.asp",
        "https://www.investopedia.com/terms/r/risktolerance.asp",
        "https://www.investopedia.com/terms/m/modernportfoliotheory.asp",
        "https://www.investopedia.com/terms/i/investment.asp",
        "https://www.investopedia.com/terms/s/stock.asp",
        "https://www.investopedia.com/terms/b/bond.asp",
        "https://www.investopedia.com/terms/m/mutualfund.asp",
        "https://www.investopedia.com/terms/e/etf.asp",
        "https://www.investopedia.com/terms/r/reit.asp",
        "https://www.investopedia.com/terms/h/hedgefund.asp",
        "https://www.investopedia.com/terms/i/indexfund.asp",
        "https://www.investopedia.com/terms/c/cryptocurrency.asp",
        "https://www.investopedia.com/terms/r/retirement.asp"
    ]
    
    articles = []
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    print(f"🕷️  Scraping {min(max_articles, len(target_urls))} Investopedia articles...")
    
    for i, url in enumerate(target_urls[:max_articles]):
        try:
            print(f"  [{i+1}/{min(max_articles, len(target_urls))}] {url}")
            
            # Rate limiting
            time.sleep(2)
            
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract title
            title_elem = soup.find('h1')
            title = title_elem.get_text().strip() if title_elem else "Unknown Title"
            title = re.sub(r'\s+', ' ', title)
            
            # Extract content from paragraphs
            content_parts = []
            for p in soup.find_all('p'):
                text = p.get_text().strip()
                if len(text) > 50:  # Filter short fragments
                    content_parts.append(text)
            
            content = ' '.join(content_parts[:20])  # Limit to first 20 paragraphs
            content = re.sub(r'\s+', ' ', content)
            
            # Skip if content too short
            if len(content) < 200:
                print(f"    ⚠️  Content too short, skipping")
                continue
            
            # Extract category from URL
            url_parts = url.split('/')
            category = "Investing"
            if 'terms' in url_parts:
                term_idx = url_parts.index('terms')
                if term_idx + 1 < len(url_parts):
                    letter = url_parts[term_idx + 1]
                    category = f"Terms ({letter.upper()})"
            
            # Extract summary (first paragraph)
            summary = content_parts[0] if content_parts else ""
            summary = summary[:300] + "..." if len(summary) > 300 else summary
            
            # Extract tags from title and content
            tags = []
            keywords = ['investment', 'portfolio', 'stock', 'bond', 'fund', 'risk', 
                       'return', 'diversification', 'asset', 'market']
            for keyword in keywords:
                if keyword.lower() in content.lower() or keyword.lower() in title.lower():
                    tags.append(keyword.title())
            
            # Calculate word count
            word_count = len(content.split())
            
            # Generate unique ID
            article_id = f"article_{int(time.time())}_{i}"
            
            # Create article dict matching SemanticEngine format
            article = {
                'id': article_id,
                'title': title,
                'content': content,
                'url': url,
                'category': category,
                'summary': summary,
                'tags': tags,
                'word_count': word_count,
                'author': 'Investopedia',
                'scraped_at': datetime.now().isoformat()
            }
            
            articles.append(article)
            print(f"    ✅ {title[:60]}... ({word_count} words)")
            
        except Exception as e:
            print(f"    ❌ Error: {e}")
            continue
    
    # Save to JSON
    output_dir_path = Path(output_dir)
    output_dir_path.mkdir(parents=True, exist_ok=True)
    
    output_file = output_dir_path / 'articles.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(articles, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Scraped {len(articles)} articles")
    print(f"💾 Saved to: {output_file}")
    
    return articles


if __name__ == "__main__":
    articles = scrape_investopedia_articles(max_articles=15)
    print(f"\n📊 Total articles: {len(articles)}")
    if articles:
        print(f"📄 Sample: {articles[0]['title']}")