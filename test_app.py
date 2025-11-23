import unittest
import json
from app import app, count_words_sentences, score_salutation, score_content, score_grammar, score_vocabulary, score_clarity, score_engagement

class TestCommunicationScorer(unittest.TestCase):
    
    def setUp(self):
        """Set up test client"""
        self.app = app
        self.client = self.app.test_client()
        self.sample_transcript = """Hello everyone, myself Muskan, studying in class 8th B section from Christ Public School. 
I am 13 years old. I live with my family. There are 3 people in my family, me, my mother and my father.
One special thing about my family is that they are very kind hearted to everyone and soft spoken. One thing I really enjoy is play, playing cricket and taking wickets.
A fun fact about me is that I see in mirror and talk by myself. One thing people don't know about me is that I once stole a toy from one of my cousin.
My favorite subject is science because it is very interesting. Through science I can explore the whole world and make the discoveries and improve the lives of others. 
Thank you for listening."""
    
    def test_health_endpoint(self):
        """Test health check endpoint"""
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'healthy')
    
    def test_score_endpoint_success(self):
        """Test scoring endpoint with valid transcript"""
        response = self.client.post('/api/score',
                                   data=json.dumps({'transcript': self.sample_transcript}),
                                   content_type='application/json')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        
        # Check response structure
        self.assertIn('overall_score', data)
        self.assertIn('words', data)
        self.assertIn('sentences', data)
        self.assertIn('criteria', data)
        
        # Check score range
        self.assertGreaterEqual(data['overall_score'], 0)
        self.assertLessEqual(data['overall_score'], 100)
        
        # Check criteria count
        self.assertEqual(len(data['criteria']), 8)
    
    def test_score_endpoint_empty_transcript(self):
        """Test scoring endpoint with empty transcript"""
        response = self.client.post('/api/score',
                                   data=json.dumps({'transcript': ''}),
                                   content_type='application/json')
        self.assertEqual(response.status_code, 400)
    
    def test_count_words_sentences(self):
        """Test word and sentence counting"""
        text = "Hello. I am a student. I like coding."
        word_count, sentence_count, words = count_words_sentences(text)
        
        self.assertEqual(word_count, 8)
        self.assertEqual(sentence_count, 3)
        self.assertIsInstance(words, list)
    
    def test_score_salutation_excellent(self):
        """Test excellent salutation scoring"""
        text = "I am excited to introduce myself today."
        score, feedback = score_salutation(text)
        self.assertEqual(score, 5)
        self.assertIn("Excellent", feedback)
    
    def test_score_salutation_good(self):
        """Test good salutation scoring"""
        text = "Good morning everyone. My name is John."
        score, feedback = score_salutation(text)
        self.assertEqual(score, 4)
        self.assertIn("Good", feedback)
    
    def test_score_salutation_normal(self):
        """Test normal salutation scoring"""
        text = "Hello. My name is Jane."
        score, feedback = score_salutation(text)
        self.assertEqual(score, 2)
    
    def test_score_content_with_keywords(self):
        """Test content scoring with keywords"""
        text = "My name is John. I am 15 years old. I study at ABC School. I live with my family. I enjoy playing cricket."
        word_count, _, words = count_words_sentences(text)
        score, feedback = score_content(text, words)
        
        self.assertGreater(score, 15)  # Should have most must-have items
        self.assertIn("essential", feedback.lower())
    
    def test_score_vocabulary_high_ttr(self):
        """Test vocabulary scoring with high TTR"""
        words = ['unique', 'different', 'varied', 'diverse', 'distinct']
        score, feedback = score_vocabulary(words)
        
        self.assertGreater(score, 6)  # High TTR should get good score
        self.assertIn("TTR", feedback)
    
    def test_score_vocabulary_low_ttr(self):
        """Test vocabulary scoring with low TTR"""
        words = ['the', 'the', 'the', 'is', 'is', 'and', 'and']
        score, feedback = score_vocabulary(words)
        
        self.assertLess(score, 8)  # Low TTR should get lower score
    
    def test_score_clarity_no_fillers(self):
        """Test clarity scoring with no filler words"""
        text = "I enjoy studying mathematics and science. They are fascinating subjects."
        word_count, _, words = count_words_sentences(text)
        score, feedback = score_clarity(text, words)
        
        self.assertGreater(score, 12)  # No fillers should get high score
    
    def test_score_clarity_with_fillers(self):
        """Test clarity scoring with filler words"""
        text = "Um, like, I actually, you know, enjoy, um, studying."
        word_count, _, words = count_words_sentences(text)
        score, feedback = score_clarity(text, words)
        
        self.assertLess(score, 10)  # Many fillers should get lower score
    
    def test_score_engagement_positive(self):
        """Test engagement scoring with positive text"""
        text = "I am excited and thrilled to share my wonderful experiences. I love learning and exploring new things!"
        score, feedback = score_engagement(text)
        
        self.assertGreater(score, 10)  # Positive text should score well
        self.assertIn("Positive", feedback)
    
    def test_score_engagement_neutral(self):
        """Test engagement scoring with neutral text"""
        text = "I am a student. I study various subjects. I attend classes regularly."
        score, feedback = score_engagement(text)
        
        self.assertGreater(score, 5)
        self.assertLess(score, 13)
    
    def test_sample_transcript_complete(self):
        """Test complete scoring with sample transcript"""
        response = self.client.post('/api/score',
                                   data=json.dumps({'transcript': self.sample_transcript}),
                                   content_type='application/json')
        data = json.loads(response.data)
        
        # Expected approximate score (should be around 80-90)
        self.assertGreaterEqual(data['overall_score'], 75)
        self.assertLessEqual(data['overall_score'], 95)
        
        # Check word count
        self.assertGreaterEqual(data['words'], 120)
        
        # Verify all criteria are present
        criteria_names = [c['name'] for c in data['criteria']]
        expected_criteria = [
            'Salutation Level',
            'Content & Structure',
            'Flow & Structure',
            'Speech Rate',
            'Language & Grammar',
            'Vocabulary Richness',
            'Clarity',
            'Engagement & Positivity'
        ]
        
        for expected in expected_criteria:
            self.assertIn(expected, criteria_names)
    
    def test_short_transcript(self):
        """Test scoring with very short transcript"""
        short_text = "Hi, I am John."
        response = self.client.post('/api/score',
                                   data=json.dumps({'transcript': short_text}),
                                   content_type='application/json')
        data = json.loads(response.data)
        
        # Should still return valid response
        self.assertEqual(response.status_code, 200)
        self.assertIn('overall_score', data)
        self.assertGreater(data['overall_score'], 0)
    
    def test_long_transcript(self):
        """Test scoring with very long transcript"""
        long_text = " ".join(["I am a student and I enjoy learning." for _ in range(50)])
        response = self.client.post('/api/score',
                                   data=json.dumps({'transcript': long_text}),
                                   content_type='application/json')
        data = json.loads(response.data)
        
        self.assertEqual(response.status_code, 200)
        self.assertGreater(data['words'], 300)
    
    def test_special_characters_handling(self):
        """Test handling of special characters"""
        text = "Hello!!! I'm John... I love coding & mathematics. It's amazing!!!"
        response = self.client.post('/api/score',
                                   data=json.dumps({'transcript': text}),
                                   content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertGreater(data['overall_score'], 0)

class TestScoringLogic(unittest.TestCase):
    """Test individual scoring functions"""
    
    def test_grammar_perfect(self):
        """Test grammar scoring with perfect text"""
        text = "I am a student. I study at school. I enjoy learning."
        score, feedback = score_grammar(text, 10)
        
        self.assertGreaterEqual(score, 12)  # Should be high score
    
    def test_vocabulary_calculation(self):
        """Test TTR calculation"""
        # 5 unique words out of 10 total = 0.5 TTR
        words = ['i', 'am', 'a', 'student', 'i', 'am', 'a', 'student', 'i', 'am']
        score, feedback = score_vocabulary(words)
        
        self.assertIn("0.30", feedback)  # TTR = 4/10 = 0.4
    
    def test_filler_word_detection(self):
        """Test filler word detection"""
        text = "Um, so like, you know, I actually think, um, that like..."
        word_count, _, words = count_words_sentences(text)
        score, feedback = score_clarity(text, words)
        
        # Should detect multiple filler words
        self.assertIn("filler", feedback.lower())

def run_tests():
    """Run all tests and generate report"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestCommunicationScorer))
    suite.addTests(loader.loadTestsFromTestCase(TestScoringLogic))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    print(f"Tests Run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("="*70)
    
    return result.wasSuccessful()

if __name__ == '__main__':
    success = run_tests()
    exit(0 if success else 1)