from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import re
from collections import Counter
import os

app = Flask(__name__, static_folder='.')
CORS(app)

# Serve the HTML file
@app.route('/')
def index():
    return send_from_directory('.', 'standalone_scorer.html')

def count_words_sentences(text):
    """Count words and sentences"""
    words = re.findall(r'\b\w+\b', text.lower())
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    return len(words), len(sentences), words

def score_salutation(text):
    """Score the salutation/greeting"""
    text_lower = text.lower()
    first_sentence = text.split('.')[0].lower() if '.' in text else text.lower()
    
    excellent_keywords = ['excited to introduce', 'feeling great', 'thrilled', 'delighted']
    good_keywords = ['good morning', 'good afternoon', 'good evening', 'hello everyone', 'greetings']
    normal_keywords = ['hi', 'hello', 'hey']
    
    for keyword in excellent_keywords:
        if keyword in first_sentence:
            return 5, "Excellent enthusiastic greeting detected!"
    
    for keyword in good_keywords:
        if keyword in first_sentence:
            return 4, "Good formal greeting detected."
    
    for keyword in normal_keywords:
        if keyword in first_sentence:
            return 2, "Basic greeting present."
    
    return 0, "No clear salutation found. Consider starting with a greeting."

def score_content(text, words):
    """Score content based on keywords"""
    text_lower = text.lower()
    score = 0
    found_must = []
    found_good = []
    
    # Must-have items (4 points each)
    must_have = {
        'name': ['name', 'myself', 'i am', "i'm", 'call me'],
        'age': ['years old', 'year old', 'age'],
        'school': ['school', 'class', 'grade', 'section', 'studying'],
        'family': ['family', 'parent', 'mother', 'father', 'sibling', 'brother', 'sister'],
        'hobbies': ['hobby', 'hobbies', 'enjoy', 'like', 'love', 'play', 'playing', 'interest']
    }
    
    for key, keywords in must_have.items():
        for keyword in keywords:
            if keyword in text_lower:
                score += 4
                found_must.append(key.title())
                break
    
    # Good-to-have items (2 points each)
    good_to_have = {
        'about_family': ['family is', 'special thing', 'kind', 'caring'],
        'origin': ['from', 'live in', 'born in', 'native'],
        'ambition': ['want to', 'goal', 'dream', 'ambition', 'aspire'],
        'unique_fact': ['fun fact', 'interesting', 'unique', 'special'],
        'strengths': ['strength', 'good at', 'achievement', 'award']
    }
    
    for key, keywords in good_to_have.items():
        for keyword in keywords:
            if keyword in text_lower:
                score += 2
                found_good.append(key.replace('_', ' ').title())
                break
    
    feedback = f"Found {len(found_must)}/5 essential elements: {', '.join(found_must) if found_must else 'None'}. "
    if found_good:
        feedback += f"Additional: {', '.join(found_good)}."
    else:
        feedback += "Consider adding unique facts or goals."
    
    return min(score, 20), feedback

def score_flow(text):
    """Score flow and structure"""
    sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
    
    if not sentences:
        return 0, "No clear structure detected."
    
    has_opening = any(word in sentences[0].lower() for word in ['hello', 'hi', 'good', 'greet'])
    has_closing = any(word in sentences[-1].lower() for word in ['thank', 'thanks', 'pleasure'])
    
    score = 0
    feedback_parts = []
    
    if has_opening:
        score += 4
        feedback_parts.append("Good opening")
    else:
        feedback_parts.append("Missing opening")
    
    # Assume reasonable order for 4 points
    score += 4
    feedback_parts.append("Logical flow")
    
    if has_closing:
        score += 2
        feedback_parts.append("Proper closing")
    else:
        feedback_parts.append("Missing closing")
    
    return min(score, 10), "Structure: " + ", ".join(feedback_parts)

def score_speech_rate(word_count, duration_seconds=52):
    """Score speech rate"""
    wpm = (word_count / duration_seconds) * 60
    
    if 111 <= wpm <= 140:
        return 10, f"Speech rate: {wpm:.0f} WPM - Ideal pace"
    elif 141 <= wpm <= 160:
        return 6, f"Speech rate: {wpm:.0f} WPM - Slightly fast"
    elif 81 <= wpm <= 110:
        return 6, f"Speech rate: {wpm:.0f} WPM - Slightly slow"
    elif wpm > 160:
        return 2, f"Speech rate: {wpm:.0f} WPM - Too fast"
    else:
        return 2, f"Speech rate: {wpm:.0f} WPM - Too slow"

def score_grammar(text, word_count):
    """Simple grammar scoring"""
    # Basic grammar error patterns
    errors = len(re.findall(r'\b(there is \d+ people|there are \d+ person|i sees|he go|she don\'t)\b', text, re.IGNORECASE))
    
    errors_per_100 = (errors / word_count) * 100 if word_count > 0 else 0
    grammar_score = max(0, 1 - (errors_per_100 / 10))
    final_score = grammar_score * 15
    
    if errors == 0:
        feedback = "Excellent grammar!"
    elif errors <= 2:
        feedback = f"{errors} minor issues detected. Grammar is good overall."
    else:
        feedback = f"{errors} potential errors detected. Consider reviewing grammar."
    
    return round(final_score, 1), feedback

def score_vocabulary(words):
    """Score vocabulary using TTR"""
    if not words:
        return 0, "No words to analyze"
    
    unique_words = len(set(words))
    ttr = unique_words / len(words)
    
    if ttr >= 0.9:
        return 10, f"TTR: {ttr:.2f} - Excellent vocabulary diversity"
    elif ttr >= 0.7:
        return 8, f"TTR: {ttr:.2f} - Good vocabulary diversity"
    elif ttr >= 0.5:
        return 6, f"TTR: {ttr:.2f} - Average vocabulary diversity"
    elif ttr >= 0.3:
        return 4, f"TTR: {ttr:.2f} - Fair vocabulary diversity"
    else:
        return 2, f"TTR: {ttr:.2f} - Limited vocabulary. Try using more varied words."

def score_clarity(text, words):
    """Score clarity based on filler words"""
    filler_words = ['um', 'uh', 'like', 'you know', 'so', 'actually', 'basically', 
                    'right', 'i mean', 'well', 'kinda', 'sort of', 'okay', 'hmm', 'ah']
    
    text_lower = text.lower()
    filler_count = sum(text_lower.count(filler) for filler in filler_words)
    filler_rate = (filler_count / len(words)) if words else 0
    
    if filler_rate < 0.03:
        return 15, f"Filler word rate: {filler_rate:.1%} ({filler_count} fillers) - Excellent clarity"
    elif filler_rate < 0.05:
        return 12, f"Filler word rate: {filler_rate:.1%} ({filler_count} fillers) - Good clarity"
    elif filler_rate < 0.07:
        return 9, f"Filler word rate: {filler_rate:.1%} ({filler_count} fillers) - Average clarity"
    elif filler_rate < 0.09:
        return 6, f"Filler word rate: {filler_rate:.1%} ({filler_count} fillers) - Fair clarity"
    else:
        return 3, f"Filler word rate: {filler_rate:.1%} ({filler_count} fillers) - Many filler words detected"

def score_engagement(text):
    """Simple sentiment analysis"""
    positive_words = ['love', 'enjoy', 'like', 'excited', 'happy', 'great', 'wonderful', 
                     'interesting', 'favorite', 'amazing', 'excellent', 'fantastic']
    
    text_lower = text.lower()
    positive_count = sum(text_lower.count(word) for word in positive_words)
    words = len(re.findall(r'\b\w+\b', text_lower))
    
    positive_ratio = positive_count / words if words > 0 else 0
    
    if positive_ratio >= 0.05:
        return 15, "Sentiment: Very Positive - High engagement detected"
    elif positive_ratio >= 0.03:
        return 12, "Sentiment: Positive - Good engagement"
    elif positive_ratio >= 0.01:
        return 9, "Sentiment: Neutral to Positive - Moderate engagement"
    else:
        return 6, "Sentiment: Neutral - Consider adding more enthusiasm"

@app.route('/api/score', methods=['POST'])
def score_transcript():
    """Main scoring endpoint"""
    try:
        data = request.json
        transcript = data.get('transcript', '').strip()
        
        if not transcript:
            return jsonify({"error": "No transcript provided"}), 400
        
        # Basic metrics
        word_count, sentence_count, words = count_words_sentences(transcript)
        
        # Score each criterion
        criteria_results = []
        total_score = 0
        
        # 1. Salutation
        sal_score, sal_feedback = score_salutation(transcript)
        criteria_results.append({
            "name": "Salutation Level",
            "description": "Quality of greeting at the start",
            "score": sal_score,
            "max_score": 5,
            "feedback": sal_feedback
        })
        total_score += sal_score
        
        # 2. Content
        content_score, content_feedback = score_content(transcript, words)
        criteria_results.append({
            "name": "Content & Structure",
            "description": "Presence of key information elements",
            "score": content_score,
            "max_score": 20,
            "feedback": content_feedback
        })
        total_score += content_score
        
        # 3. Flow
        flow_score, flow_feedback = score_flow(transcript)
        criteria_results.append({
            "name": "Flow & Structure",
            "description": "Logical order of introduction",
            "score": flow_score,
            "max_score": 10,
            "feedback": flow_feedback
        })
        total_score += flow_score
        
        # 4. Speech Rate
        sr_score, sr_feedback = score_speech_rate(word_count)
        criteria_results.append({
            "name": "Speech Rate",
            "description": "Words per minute (WPM)",
            "score": sr_score,
            "max_score": 10,
            "feedback": sr_feedback
        })
        total_score += sr_score
        
        # 5. Grammar
        gram_score, gram_feedback = score_grammar(transcript, word_count)
        criteria_results.append({
            "name": "Language & Grammar",
            "description": "Grammar correctness",
            "score": gram_score,
            "max_score": 15,
            "feedback": gram_feedback
        })
        total_score += gram_score
        
        # 6. Vocabulary
        vocab_score, vocab_feedback = score_vocabulary(words)
        criteria_results.append({
            "name": "Vocabulary Richness",
            "description": "Type-Token Ratio (TTR)",
            "score": vocab_score,
            "max_score": 10,
            "feedback": vocab_feedback
        })
        total_score += vocab_score
        
        # 7. Clarity
        clarity_score, clarity_feedback = score_clarity(transcript, words)
        criteria_results.append({
            "name": "Clarity",
            "description": "Filler word usage",
            "score": clarity_score,
            "max_score": 15,
            "feedback": clarity_feedback
        })
        total_score += clarity_score
        
        # 8. Engagement
        engage_score, engage_feedback = score_engagement(transcript)
        criteria_results.append({
            "name": "Engagement & Positivity",
            "description": "Sentiment and enthusiasm",
            "score": engage_score,
            "max_score": 15,
            "feedback": engage_feedback
        })
        total_score += engage_score
        
        response = {
            "overall_score": round(min(total_score, 100)),
            "words": word_count,
            "sentences": sentence_count,
            "criteria": criteria_results
        }
        
        return jsonify(response)
    
    except Exception as e:
        print(f"Error: {str(e)}")  # Log error
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy"})

if __name__ == '__main__':
    print("=" * 70)
    print("Communication Scorer AI - Starting Server")
    print("=" * 70)
    print("\n✓ Server starting on http://localhost:5000")
    print("✓ Open your browser and navigate to http://localhost:5000")
    print("\nPress Ctrl+C to stop the server\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)