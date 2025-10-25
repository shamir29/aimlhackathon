from flask import Flask, render_template, request, jsonify, session
import json
import os
from data_processor import EducationalKnowledgeProcessor

app = Flask(__name__)
app.secret_key = 'educational_tutor_secret'

@app.route('/')
def index():
    return render_template('tutor.html')

@app.route('/tutor')
def tutor():
    return render_template('tutor.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        message = data.get('message', '')
        
        # Get or initialize student profile
        if 'student_profile' not in session:
            session['student_profile'] = {
                'grade_level': 10,
                'current_topic': 'General',
                'subject_history': [],
                'complexity_preference': 'medium'
            }
        
        profile = session['student_profile']
        
        # Process query and get documents
        try:
            with open('knowledge_base_documents.jsonl', 'r') as f:
                docs = [json.loads(line) for line in f]
        except FileNotFoundError:
            # Generate knowledge base if not exists
            from generate_datasets import generate_expanded_dataset
            generate_expanded_dataset()
            processor = EducationalKnowledgeProcessor('expanded_dataset.csv')
            processor.save_for_upload('knowledge_base_documents.jsonl')
            with open('knowledge_base_documents.jsonl', 'r') as f:
                docs = [json.loads(line) for line in f]
        
        # Find relevant documents with better matching
        relevant_docs = []
        search_terms = message.lower().split()
        
        for doc in docs:
            content_lower = doc['content'].lower()
            title_lower = doc['title'].lower()
            tags_lower = doc['metadata'].get('tags', '').lower()
            
            # Score documents based on term matches
            score = 0
            for term in search_terms:
                if term in content_lower: score += 3
                if term in title_lower: score += 2
                if term in tags_lower: score += 1
            
            if score > 0:
                doc['relevance_score'] = score
                relevant_docs.append(doc)
        
        # Sort by relevance and take top matches
        relevant_docs.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        relevant_docs = relevant_docs[:3]
        
        # Generate tutor response
        response_data = generate_tutor_response(message, relevant_docs, profile)
        
        # Update student profile
        if relevant_docs:
            subject = relevant_docs[0]['metadata']['subject']
            if subject not in profile['subject_history']:
                profile['subject_history'].append(subject)
            profile['current_topic'] = relevant_docs[0]['metadata']['tags']
        
        session['student_profile'] = profile
        
        return jsonify(response_data)
    except Exception as e:
        return jsonify({'error': str(e)})

def generate_tutor_response(message, documents, profile):
    """Generate human-like tutor response with follow-up"""
    if not documents:
        return {
            'response': "I don't have information about that topic in my current knowledge base. Could you try asking about a different subject or be more specific?",
            'complexity_score': 1,
            'follow_up': "What subject would you like to explore?",
            'suggestions': ["Physics", "Chemistry", "Biology", "Mathematics"]
        }
    
    # Calculate complexity score
    complexity_score = calculate_complexity(documents, profile['grade_level'])
    
    # Generate contextual response
    content = documents[0]['content']
    subject = documents[0]['metadata']['subject']
    grade = int(documents[0]['metadata']['grade_level'])
    
    # Extract key information from content
    if 'Q:' in content and 'A:' in content:
        # Handle Q&A documents
        qa_parts = content.split('\n\n')
        if len(qa_parts) >= 2:
            first_qa = qa_parts[0]
            if 'A:' in first_qa:
                answer_part = first_qa.split('A:')[1].strip()
                content = answer_part
    
    # Adapt response to grade level with more detailed content
    if grade <= 9:
        response = f"Great question! Let me explain this clearly: {content[:300]}. This concept is important because it helps you understand the basic principles in a straightforward way."
        tone = "encouraging"
    elif grade <= 11:
        response = f"That's an excellent topic to explore! Here's what you need to know: {content[:400]}. Understanding this concept will help you build a strong foundation for more advanced topics."
        tone = "comprehensive"
    else:
        response = f"This is a sophisticated concept worth examining in detail: {content[:500]}. This knowledge forms a critical component of advanced understanding in this field."
        tone = "analytical"
    
    # Generate follow-up based on query type
    follow_up, suggestions = generate_follow_up(message, subject, complexity_score)
    
    return {
        'response': response,
        'complexity_score': complexity_score,
        'follow_up': follow_up,
        'suggestions': suggestions,
        'subject': subject,
        'grade_level': grade
    }

def calculate_complexity(documents, student_grade):
    """Calculate complexity score 1-10"""
    if not documents:
        return 1
    
    doc_grade = int(documents[0]['metadata']['grade_level'])
    content_length = len(documents[0]['content'])
    
    # Base complexity on grade difference and content length
    grade_diff = abs(doc_grade - student_grade)
    length_factor = min(content_length / 200, 3)
    
    complexity = min(10, max(1, doc_grade - 5 + grade_diff + length_factor))
    return int(complexity)

def generate_follow_up(message, subject, complexity):
    """Generate contextual follow-up questions"""
    if complexity >= 7:
        return "This is quite complex. Should I break it down into simpler parts?", ["Simplify this", "Give me an example", "Show related topics"]
    elif any(word in message.lower() for word in ["define", "what is", "meaning"]):
        return "Would you like to see a practical example of this concept?", [f"Example of {subject}", "Practice questions", "Why is this important?"]
    elif "example" in message.lower():
        return "Does this example make sense? Ready to try a practice question?", ["Test my knowledge", "More examples", "Explain in detail"]
    elif any(word in message.lower() for word in ["why", "importance", "significant"]):
        return "Want to explore how this applies in real life?", ["Real world uses", "Practice problems", "Related concepts"]
    else:
        return f"Ready to explore more about {subject}?", [f"More about {subject}", "Practice questions", "Related topics"]

@app.route('/update_profile', methods=['POST'])
def update_profile():
    data = request.json
    if 'student_profile' not in session:
        session['student_profile'] = {}
    
    session['student_profile'].update(data)
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(debug=True, port=5001)