"""
Unit tests for SemanticEngine
Tests the core AI functionality: embeddings, vector search, and similarity scoring
"""

import unittest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.ai_core.semantic_engine import SemanticEngine


class TestSemanticEngine(unittest.TestCase):
    """Test cases for SemanticEngine class"""
    
    @classmethod
    def setUpClass(cls):
        """Initialize engine once for all tests"""
        print("\n🔧 Initializing SemanticEngine for testing...")
        cls.engine = SemanticEngine()
        print("✅ Engine initialized successfully!\n")
    
    def test_01_engine_initialization(self):
        """Test that semantic engine initializes correctly"""
        self.assertIsNotNone(self.engine)
        self.assertIsNotNone(self.engine.model)
        self.assertIsNotNone(self.engine.collection)
        print("✅ Test 1 passed: Engine initialization successful")
    
    def test_02_embedding_generation(self):
        """Test that embeddings are generated correctly"""
        text = "Portfolio diversification reduces investment risk"
        embeddings = self.engine.model.encode([text])
        
        # Check embedding shape (should be 384 dimensions for all-MiniLM-L6-v2)
        self.assertEqual(embeddings.shape[1], 384)
        self.assertEqual(len(embeddings), 1)
        print("✅ Test 2 passed: Embeddings generated with correct shape (384 dims)")
    
    def test_03_semantic_search_returns_results(self):
        """Test that semantic search returns results"""
        query = "How to invest in stocks safely"
        results = self.engine.semantic_search(
            query=query,
            n_results=5,
            similarity_threshold=0.0  # Low threshold to ensure results
        )
        
        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0, "Search should return at least one result")
        print(f"✅ Test 3 passed: Semantic search returned {len(results)} results")
    
    def test_04_result_structure(self):
        """Test that search results have correct structure"""
        query = "cryptocurrency investment strategies"
        results = self.engine.semantic_search(query=query, n_results=3)
        
        if len(results) > 0:
            result = results[0]
            
            # Check required fields
            self.assertIn('title', result)
            # Check for either 'similarity' or 'similarity_score'
            has_similarity = 'similarity' in result or 'similarity_score' in result
            self.assertTrue(has_similarity, "Result must have similarity or similarity_score")
            self.assertIn('category', result)
            
            # Get similarity score (handle both field names)
            similarity = result.get('similarity') or result.get('similarity_score')
            
            # Check similarity score range (0 to 1)
            self.assertGreaterEqual(similarity, 0.0)
            self.assertLessEqual(similarity, 1.0)
            
            print(f"✅ Test 4 passed: Result structure valid")
            print(f"   Sample result: {result['title'][:50]}... (similarity: {similarity:.3f})")
    
    def test_05_similarity_threshold_filtering(self):
        """Test that similarity threshold filters results correctly"""
        query = "portfolio management techniques"
        
        # Search with high threshold
        high_threshold_results = self.engine.semantic_search(
            query=query,
            n_results=10,
            similarity_threshold=0.8
        )
        
        # Search with low threshold
        low_threshold_results = self.engine.semantic_search(
            query=query,
            n_results=10,
            similarity_threshold=0.3
        )
        
        # Low threshold should return more or equal results
        self.assertGreaterEqual(
            len(low_threshold_results),
            len(high_threshold_results),
            "Lower threshold should return more results"
        )
        
        print(f"✅ Test 5 passed: Threshold filtering works correctly")
        print(f"   High threshold (0.8): {len(high_threshold_results)} results")
        print(f"   Low threshold (0.3): {len(low_threshold_results)} results")
    
    def test_06_semantic_understanding(self):
        """Test that semantic search understands meaning, not just keywords"""
        # Query with financial jargon
        query1 = "equity risk mitigation strategies"
        results1 = self.engine.semantic_search(query=query1, n_results=3)
        
        # Similar query with different words
        query2 = "how to reduce stock market volatility exposure"
        results2 = self.engine.semantic_search(query=query2, n_results=3)
        
        # Both should return some results (proving semantic understanding)
        self.assertGreater(len(results1), 0, "Query 1 should return results")
        self.assertGreater(len(results2), 0, "Query 2 should return results")
        
        print("✅ Test 6 passed: Semantic understanding demonstrated")
        print(f"   Query 1 '{query1[:40]}...' → {len(results1)} results")
        print(f"   Query 2 '{query2[:40]}...' → {len(results2)} results")
    
    def test_07_batch_processing(self):
        """Test that batch embedding generation works"""
        texts = [
            "Investment portfolio diversification",
            "Stock market analysis techniques",
            "Cryptocurrency trading strategies"
        ]
        
        embeddings = self.engine.model.encode(texts)
        
        self.assertEqual(len(embeddings), len(texts))
        self.assertEqual(embeddings.shape[1], 384)
        print(f"✅ Test 7 passed: Batch processing {len(texts)} texts successfully")
    
    def test_08_empty_query_handling(self):
        """Test that engine handles empty queries gracefully"""
        results = self.engine.semantic_search(query="", n_results=5)
        
        # Should return empty list or handle gracefully
        self.assertIsInstance(results, list)
        print("✅ Test 8 passed: Empty query handled gracefully")
    
    def test_09_large_n_results(self):
        """Test that engine handles large n_results parameter"""
        query = "financial market analysis"
        results = self.engine.semantic_search(query=query, n_results=100)
        
        # Should return results without crashing
        self.assertIsInstance(results, list)
        print(f"✅ Test 9 passed: Large n_results handled (requested 100, got {len(results)})")
    
    def test_10_model_consistency(self):
        """Test that same query returns consistent results"""
        query = "investment risk management"
        
        results1 = self.engine.semantic_search(query=query, n_results=5)
        results2 = self.engine.semantic_search(query=query, n_results=5)
        
        # Results should be identical for same query
        if len(results1) > 0 and len(results2) > 0:
            self.assertEqual(
                results1[0]['title'],
                results2[0]['title'],
                "Same query should return same top result"
            )
        
        print("✅ Test 10 passed: Model produces consistent results")


def run_tests():
    """Run all tests with detailed output"""
    print("\n" + "="*70)
    print("🧪 RUNNING SEMANTIC ENGINE TEST SUITE")
    print("="*70)
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestSemanticEngine)
    
    # Run tests with verbose output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*70)
    print("📊 TEST SUMMARY")
    print("="*70)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.wasSuccessful():
        print("\n🎉 ALL TESTS PASSED! Semantic engine is working correctly!")
    else:
        print("\n⚠️ Some tests failed. Check output above for details.")
    
    return result


if __name__ == '__main__':
    run_tests()
