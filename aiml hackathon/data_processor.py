import pandas as pd
import json
import boto3
from typing import Dict, List

class EducationalKnowledgeProcessor:
    def __init__(self, csv_path: str):
        self.df = pd.read_csv(csv_path)
        
    def prepare_documents(self) -> List[Dict]:
        documents = []
        
        for _, row in self.df.iterrows():
            # Main content document
            doc = {
                "documentId": f"content_{row['id']}",
                "title": f"{row['subject']} - {row['tags']}",
                "content": row['text'],
                "metadata": {
                    "subject": row['subject'],
                    "grade_level": str(row['grade_level']),
                    "source": row['source'],
                    "tags": row['tags'],
                    "summary": row['summary'],
                    "type": "content"
                }
            }
            documents.append(doc)
            
            # Q&A pairs as separate documents
            qa_doc = {
                "documentId": f"qa_{row['id']}",
                "title": f"Q&A: {row['tags']}",
                "content": f"Q: {row['q1']}\nA: {row['a1']}\n\nQ: {row['q2']}\nA: {row['a2']}",
                "metadata": {
                    "subject": row['subject'],
                    "grade_level": str(row['grade_level']),
                    "tags": row['tags'],
                    "type": "qa"
                }
            }
            documents.append(qa_doc)
            
        return documents
    
    def save_for_upload(self, output_path: str):
        documents = self.prepare_documents()
        with open(output_path, 'w') as f:
            for doc in documents:
                f.write(json.dumps(doc) + '\n')
        print(f"Prepared {len(documents)} documents for upload")

# Usage - commented out for web app
# processor = EducationalKnowledgeProcessor("expanded_dataset.csv")
# processor.save_for_upload("knowledge_base_documents.jsonl")