from flask import Flask, render_template, request, jsonify
import json
import os
import pandas as pd
# from data_processor import EducationalKnowledgeProcessor  # Not needed for universal processing
from generate_datasets import generate_expanded_dataset

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('advanced_index.html')

@app.route('/upload_dataset', methods=['POST'])
def upload_dataset():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file uploaded'})
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'})
        
        if file and file.filename.endswith('.csv'):
            filename = 'uploaded_dataset.csv'
            file.save(filename)
            
            # Analyze uploaded dataset
            df = pd.read_csv(filename)
            columns = df.columns.tolist()
            
            # Handle different column formats
            subjects = []
            grades = []
            
            # Check for subject columns (case insensitive)
            subject_cols = [col for col in columns if 'subject' in col.lower()]
            if subject_cols:
                subjects = df[subject_cols[0]].unique().tolist()
            
            # Check for grade columns (case insensitive)
            grade_cols = [col for col in columns if 'grade' in col.lower()]
            if grade_cols:
                grades = sorted(df[grade_cols[0]].unique().tolist())
            
            stats = {
                'total_records': len(df),
                'columns': columns,
                'subjects': subjects,
                'grades': grades
            }
            return jsonify({'success': True, 'stats': stats, 'filename': filename})
        else:
            return jsonify({'success': False, 'error': 'Please upload a CSV file'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/generate_dataset', methods=['POST'])
def generate_dataset():
    try:
        df = generate_expanded_dataset()
        stats = {
            'total_records': len(df),
            'subjects': df['subject'].unique().tolist(),
            'grades': sorted(df['grade_level'].unique().tolist()),
            'subject_counts': df['subject'].value_counts().to_dict()
        }
        return jsonify({'success': True, 'stats': stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/process_dataset', methods=['POST'])
def process_dataset():
    try:
        data = request.json or {}
        dataset_file = data.get('dataset', 'expanded_dataset.csv')
        
        # Check if file exists, fallback to expanded dataset
        if not os.path.exists(dataset_file):
            if not os.path.exists('expanded_dataset.csv'):
                generate_expanded_dataset()
            dataset_file = 'expanded_dataset.csv'
        
        # Universal CSV processor for any data format
        df = pd.read_csv(dataset_file)
        documents = []
        
        # Auto-detect data structure
        columns = df.columns.tolist()
        subject_cols = [col for col in columns if 'subject' in col.lower()]
        grade_cols = [col for col in columns if 'grade' in col.lower()]
        
        for idx, row in df.iterrows():
            # Extract subject and grade flexibly
            subject = 'General'
            grade = 'All'
            
            if subject_cols:
                subject = str(row[subject_cols[0]])
            if grade_cols:
                grade = str(row[grade_cols[0]])
            
            # Create content from all available data
            content_parts = []
            for col, val in row.items():
                if pd.notna(val) and col not in ['Student_ID', 'Name', 'ID']:
                    content_parts.append(f"{col}: {val}")
            
            content = '. '.join(content_parts)
            
            # Create document
            doc = {
                'documentId': f'doc_{idx}',
                'title': f"{subject} - Record {idx + 1}",
                'content': content,
                'metadata': {
                    'subject': subject,
                    'grade_level': grade,
                    'type': 'data_record',
                    'source': dataset_file,
                    'record_id': str(idx)
                }
            }
            documents.append(doc)
        
        # Save processed documents
        with open('knowledge_base_documents.jsonl', 'w') as f:
            for doc in documents:
                f.write(json.dumps(doc) + '\n')
        
        # Extract unique values
        subjects = list(set(doc['metadata']['subject'] for doc in documents))
        grades = list(set(doc['metadata']['grade_level'] for doc in documents))
        doc_types = ['data_record']
        
        return jsonify({
            'success': True,
            'total_docs': len(documents),
            'subjects': subjects,
            'grades': grades,
            'doc_types': doc_types,
            'file_size': os.path.getsize('knowledge_base_documents.jsonl'),
            'message': f'Successfully processed {len(documents)} records from {dataset_file}'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': f'Processing failed: {str(e)}'})

@app.route('/advanced_query', methods=['POST'])
def advanced_query():
    try:
        data = request.json
        query = data.get('query', '')
        subject = data.get('subject', '')
        grade = data.get('grade', '')
        doc_type = data.get('doc_type', '')
        limit = int(data.get('limit', 5))
        
        # Simple CSV reading
        csv_files = ['uploaded_dataset.csv', 'expanded_dataset.csv']
        df = None
        for csv_file in csv_files:
            if os.path.exists(csv_file):
                df = pd.read_csv(csv_file)
                break
        
        if df is None:
            generate_expanded_dataset()
            df = pd.read_csv('expanded_dataset.csv')
        
        # Create simple results with full error handling
        results = []
        result_count = 0
        
        for i, (_, row) in enumerate(df.head(20).iterrows()):
            if result_count >= limit:
                break
                
            try:
                # Ultra-safe data extraction
                subject_val = 'Unknown'
                grade_val = 'N/A'
                
                try:
                    subject_val = str(row.get('Subject', row.get('subject', 'Unknown')))
                except:
                    pass
                    
                try:
                    grade_val = str(row.get('Grade', row.get('grade_level', 'N/A')))
                except:
                    pass
                
                # Create content with maximum safety
                content_parts = []
                try:
                    for col, val in row.items():
                        try:
                            if pd.notna(val) and str(col) not in ['Student_ID', 'Name']:
                                content_parts.append(f"{str(col)}: {str(val)}")
                        except:
                            continue
                except:
                    content_parts = ['Data available']
                
                content = '. '.join(content_parts[:3]) if content_parts else 'No content'
                
                # Simple query matching
                try:
                    query_match = not query or query.lower() in content.lower()
                except:
                    query_match = True
                
                if query_match:
                    result = {
                        'id': str(result_count),
                        'title': f"{subject_val} - Grade {grade_val}",
                        'content': content[:150],
                        'subject': subject_val,
                        'grade': grade_val,
                        'type': 'student_data',
                        'tags': '',
                        'source': 'Student Dataset'
                    }
                    results.append(result)
                    result_count += 1
                    
            except Exception as row_error:
                continue
        
        # Generate safe AI response
        try:
            ai_response = f"Found {len(results)} student records matching '{query}' from the dataset with {len(df)} total records."
        except:
            ai_response = "Successfully retrieved student data from the dataset."
        
        return jsonify({
            'ai_response': ai_response,
            'results': results,
            'total_found': len(results),
            'total_filtered': len(df)
        })
        
    except Exception as e:
        return jsonify({
            'ai_response': 'Unable to process query at this time. Please ensure your dataset is properly uploaded.',
            'results': [],
            'total_found': 0,
            'total_filtered': 0
        })

def generate_educational_response(query, documents, grade_level):
    """Generate contextually appropriate educational response"""
    if not documents:
        return "I cannot find the relevant information for that specific query in the current knowledge base."
    
    # Determine tone based on grade level
    grade = int(grade_level) if grade_level and grade_level.isdigit() else 10
    
    if grade <= 9:
        tone = "clear and encouraging"
        complexity = "simple"
    elif grade <= 11:
        tone = "comprehensive and explanatory"
        complexity = "standard academic"
    else:
        tone = "formal and analytical"
        complexity = "rigorous scientific"
    
    # Extract relevant content
    content_pieces = []
    subjects = set()
    grades = set()
    
    for doc in documents:
        content_pieces.append(doc.get('content', ''))
        metadata = doc.get('metadata', {})
        if metadata.get('subject'):
            subjects.add(metadata['subject'])
        if metadata.get('grade_level'):
            grades.add(metadata['grade_level'])
    
    # Generate response based on query type
    if any(word in query.lower() for word in ['define', 'what is', 'definition']):
        response = generate_definition_response(query, content_pieces, complexity)
    elif any(word in query.lower() for word in ['example', 'give an example', 'show']):
        response = generate_example_response(query, content_pieces, complexity)
    elif any(word in query.lower() for word in ['why', 'importance', 'significant']):
        response = generate_importance_response(query, content_pieces, complexity)
    else:
        response = generate_general_response(query, content_pieces, complexity)
    
    # Add source metadata
    source_info = f"\n\n**Source Metadata:**\nSubjects: {', '.join(subjects)}\nGrade Levels: {', '.join(grades)}"
    
    return response + source_info

def generate_definition_response(query, content_pieces, complexity):
    """Generate definition-focused response"""
    combined_content = ' '.join(content_pieces)
    
    if complexity == "simple":
        return f"Based on the educational materials, {extract_key_concept(query)} is explained as: {combined_content[:200]}... This concept helps students understand the basic principles in a clear and straightforward way."
    elif complexity == "standard academic":
        return f"According to the curriculum content, {extract_key_concept(query)} can be defined as: {combined_content[:300]}... This definition encompasses the fundamental aspects students need to comprehend at this academic level."
    else:
        return f"The educational resources provide a comprehensive definition: {extract_key_concept(query)} is characterized by: {combined_content[:400]}... This rigorous definition aligns with advanced academic standards."

def generate_example_response(query, content_pieces, complexity):
    """Generate example-focused response"""
    combined_content = ' '.join(content_pieces)
    
    if complexity == "simple":
        return f"Here's a helpful example from the materials: {combined_content[:250]}... This example makes the concept easier to understand and remember."
    elif complexity == "standard academic":
        return f"The educational content provides this illustrative example: {combined_content[:350]}... This case study demonstrates the practical application of the concept."
    else:
        return f"An analytical example from the academic resources: {combined_content[:450]}... This exemplifies the theoretical framework in a real-world context."

def generate_importance_response(query, content_pieces, complexity):
    """Generate importance/significance response"""
    combined_content = ' '.join(content_pieces)
    
    if complexity == "simple":
        return f"This topic is important because: {combined_content[:200]}... Understanding this helps build a strong foundation for learning."
    elif complexity == "standard academic":
        return f"The significance of this concept lies in: {combined_content[:300]}... This understanding is crucial for academic progress and practical applications."
    else:
        return f"The academic importance is demonstrated through: {combined_content[:400]}... This concept forms a critical component of advanced theoretical understanding."

def generate_general_response(query, content_pieces, complexity):
    """Generate general informational response"""
    combined_content = ' '.join(content_pieces)
    
    if complexity == "simple":
        return f"Based on the educational materials: {combined_content[:250]}... This information provides a good starting point for understanding the topic."
    elif complexity == "standard academic":
        return f"The curriculum resources indicate: {combined_content[:350]}... This comprehensive information addresses the key aspects of your inquiry."
    else:
        return f"According to the academic documentation: {combined_content[:450]}... This analysis provides a thorough examination of the subject matter."

def extract_key_concept(query):
    """Extract the main concept from the query"""
    words = query.lower().split()
    stop_words = {'what', 'is', 'define', 'the', 'a', 'an', 'of', 'in', 'for', 'to'}
    key_words = [word for word in words if word not in stop_words]
    return ' '.join(key_words[:2]) if key_words else 'the concept'

@app.route('/analytics', methods=['GET'])
def get_analytics():
    try:
        dataset_file = request.args.get('dataset', 'expanded_dataset.csv')
        
        # Check if file exists, fallback to expanded dataset
        if not os.path.exists(dataset_file):
            if not os.path.exists('expanded_dataset.csv'):
                # Generate dataset if none exists
                generate_expanded_dataset()
            dataset_file = 'expanded_dataset.csv'
        
        # Analyze raw dataset
        df = pd.read_csv(dataset_file)
        
        # Basic statistics
        total_records = len(df)
        columns = df.columns.tolist()
        
        # Subject analysis (flexible column matching)
        subjects = {}
        subject_cols = [col for col in df.columns if 'subject' in col.lower()]
        if subject_cols:
            subjects = df[subject_cols[0]].value_counts().to_dict()
        
        # Grade analysis (flexible column matching)
        grades = {}
        grade_cols = [col for col in df.columns if 'grade' in col.lower()]
        if grade_cols:
            grades = df[grade_cols[0]].value_counts().to_dict()
            grades = {str(k): v for k, v in grades.items()}
        
        # Source analysis
        sources = {}
        if 'source' in df.columns:
            sources = df['source'].value_counts().to_dict()
        
        # Tags analysis
        tags = {}
        if 'tags' in df.columns:
            all_tags = df['tags'].dropna().tolist()
            tag_counts = pd.Series(all_tags).value_counts().head(10).to_dict()
            tags = tag_counts
        
        # Content length analysis (flexible)
        content_stats = {}
        text_cols = [col for col in df.columns if col.lower() in ['text', 'content', 'description']]
        if text_cols:
            df['text_length'] = df[text_cols[0]].astype(str).str.len()
            content_stats = {
                'avg_length': int(df['text_length'].mean()),
                'min_length': int(df['text_length'].min()),
                'max_length': int(df['text_length'].max())
            }
        else:
            # Use all text columns combined
            text_data = df.select_dtypes(include=['object']).astype(str)
            if not text_data.empty:
                combined_length = text_data.apply(lambda x: len(' '.join(x)), axis=1)
                content_stats = {
                    'avg_length': int(combined_length.mean()),
                    'min_length': int(combined_length.min()),
                    'max_length': int(combined_length.max())
                }
        
        # Q&A analysis (flexible)
        qa_stats = {}
        qa_cols = [col for col in df.columns if col.lower().startswith(('q', 'a')) and any(char.isdigit() for char in col)]
        if qa_cols:
            qa_stats = {
                'total_questions': len(qa_cols) * total_records,
                'qa_columns': len(qa_cols)
            }
        elif 'Score' in df.columns:
            # For grade datasets, show score statistics
            qa_stats = {
                'avg_score': float(df['Score'].mean()),
                'min_score': float(df['Score'].min()),
                'max_score': float(df['Score'].max())
            }
        
        return jsonify({
            'dataset_file': dataset_file,
            'total_records': total_records,
            'columns': columns,
            'subjects': subjects,
            'grades': grades,
            'sources': sources,
            'tags': tags,
            'content_stats': content_stats,
            'qa_stats': qa_stats,
            'dataset_type': 'grades' if 'Score' in columns else 'educational'
        })
    except Exception as e:
        return jsonify({'error': str(e)})

if __name__ == '__main__':
    app.run(debug=True, port=5000)