"""
Simple working tests for RecommendationEngine
Tests that YOUR actual functions work correctly
"""

import unittest
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.ai_core.semantic_engine import SemanticEngine
from src.ai_core.recommendation_engine import RecommendationEngine


class TestRecommendationEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        print("\n🔧 Setting up test...")
        cls.semantic_engine = SemanticEngine()
        cls.engine = RecommendationEngine(cls.semantic_engine)
        print("✅ Engines ready!\n")
    
    def test_content_based_works(self):
        """Test that content-based recommendations work"""
        text = "Portfolio diversification reduces investment risk across asset classes."
        
        results = self.engine.recommend_similar_articles(
            source_content=text,
            n_recommendations=5
        )
        
        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0)
        print(f"✅ Content-based: Got {len(results)} recommendations")
    
    def test_trending_works(self):
        """Test that trending recommendations work"""
        results = self.engine.get_trending_recommendations(n_recommendations=5)
        
        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0)
        print(f"✅ Trending: Got {len(results)} articles")
    
    def test_diversified_works(self):
        """Test that diversified recommendations work"""
        results = self.engine.get_diversified_recommendations(n_recommendations=5)
        
        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0)
        print(f"✅ Diversified: Got {len(results)} articles")
    
    def test_all_4_algorithms(self):
        """Integration test: ALL 4 algorithms functional"""
        print("\n🔍 Testing all 4 recommendation algorithms...")
        
        # Algorithm 1: Content-based
        content = self.engine.recommend_similar_articles(
            source_content="cryptocurrency trading strategies",
            n_recommendations=3
        )
        self.assertGreater(len(content), 0)
        print("   ✓ Algorithm 1: Content-Based - WORKS")
        
        # Algorithm 2: Trending
        trending = self.engine.get_trending_recommendations(n_recommendations=3)
        self.assertGreater(len(trending), 0)
        print("   ✓ Algorithm 2: Trending - WORKS")
        
        # Algorithm 3: Diversified
        diversified = self.engine.get_diversified_recommendations(n_recommendations=3)
        self.assertGreater(len(diversified), 0)
        print("   ✓ Algorithm 3: Diversified - WORKS")
        
        # Algorithm 4: Advanced search (semantic engine)
        search = self.semantic_engine.semantic_search(
            query="investment portfolio management",
            n_results=3
        )
        self.assertGreater(len(search), 0)
        print("   ✓ Algorithm 4: Advanced Search - WORKS")
        
        print("\n🎉 ALL 4 ALGORITHMS WORKING!")


if __name__ == '__main__':
    print("\n" + "="*70)
    print("�� TESTING RECOMMENDATION ENGINE")
    print("="*70)
    
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestRecommendationEngine)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print("\n" + "="*70)
    print("📊 RESULTS")
    print("="*70)
    print(f"Tests run: {result.testsRun}")
    print(f"Passed: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failed: {len(result.failures) + len(result.errors)}")
    
    if result.wasSuccessful():
        print("\n🎉 ALL TESTS PASSED!")
    
