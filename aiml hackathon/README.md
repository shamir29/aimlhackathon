# AI Educational Knowledge Base

Transform your educational dataset into an intelligent Q&A system using AI.

## Quick Start

1. **Process your data:**
```python
from data_processor import EducationalKnowledgeProcessor
processor = EducationalKnowledgeProcessor("learn_ease_dataset_10000.csv")
processor.save_for_upload("knowledge_base_documents.jsonl")
```

2. **Setup AI System:**
```python
from setup_knowledge_base import setup_complete_system
app_id, index_id, data_source_id = setup_complete_system()
```

3. **Query the system:**
```python
from ai_client import AIEducationClient
client = AIEducationClient(app_id)

# Get definition
response = client.get_definition("thermodynamics", subject="Physics")

# Get examples  
response = client.get_examples("ancient history", subject="History")

# Filter by grade level
response = client.query_with_filters("What is cell biology?", 
                                   subject="Biology", 
                                   grade_level="10")
```

## Features

- **Subject Filtering**: Query specific subjects (History, Physics, Biology, Chemistry)
- **Grade Level Filtering**: Target specific grade levels (8-12)
- **Q&A Retrieval**: Access structured question-answer pairs
- **Content Summarization**: Get concise summaries of topics
- **Example Generation**: Retrieve illustrative examples and case studies

## Data Structure

Your dataset is transformed into two document types:
- **Content Documents**: Full text with metadata
- **Q&A Documents**: Structured question-answer pairs

Both include filterable metadata for subject, grade level, and tags.