import pandas as pd
import random

def generate_expanded_dataset():
    subjects = ['Physics', 'Chemistry', 'Biology', 'History', 'Mathematics', 'Geography', 'Literature', 'Computer Science']
    grades = [8, 9, 10, 11, 12]
    sources = ['OpenTextbook_A', 'OpenTextbook_B', 'OpenTextbook_C', 'Khan_Academy', 'MIT_OpenCourse', 'Stanford_Online']
    
    topics = {
        'Physics': ['thermodynamics', 'quantum mechanics', 'electromagnetism', 'optics', 'mechanics', 'waves'],
        'Chemistry': ['organic chemistry', 'inorganic chemistry', 'physical chemistry', 'biochemistry', 'analytical chemistry'],
        'Biology': ['cell biology', 'genetics', 'ecology', 'evolution', 'anatomy', 'molecular biology'],
        'History': ['ancient history', 'world wars', 'renaissance', 'industrial revolution', 'cold war'],
        'Mathematics': ['calculus', 'algebra', 'geometry', 'statistics', 'trigonometry', 'probability'],
        'Geography': ['climate change', 'plate tectonics', 'human geography', 'cartography', 'oceanography'],
        'Literature': ['shakespeare', 'poetry analysis', 'modern literature', 'classical literature', 'creative writing'],
        'Computer Science': ['algorithms', 'data structures', 'programming', 'artificial intelligence', 'databases']
    }
    
    data = []
    for i in range(1, 501):  # Generate 500 records
        subject = random.choice(subjects)
        topic = random.choice(topics[subject])
        grade = random.choice(grades)
        source = random.choice(sources)
        
        text = f"In {topic}, students explore advanced concepts and applications. This comprehensive study covers theoretical foundations, practical examples, and real-world applications. Students engage with complex problems and develop critical thinking skills through hands-on exercises and collaborative projects."
        
        summary = f"{topic.title()} involves understanding key principles and their applications in {subject.lower()}."
        
        q1 = f"What are the key concepts in {topic}?"
        a1 = f"The key concepts in {topic} include fundamental principles, theoretical frameworks, and practical applications relevant to {subject}."
        
        q2 = f"How is {topic} applied in real-world scenarios?"
        a2 = f"{topic.title()} is applied in various real-world scenarios including research, industry applications, and technological innovations."
        
        data.append({
            'id': i,
            'subject': subject,
            'grade_level': grade,
            'source': source,
            'text': text,
            'summary': summary,
            'q1': q1,
            'a1': a1,
            'q2': q2,
            'a2': a2,
            'tags': topic
        })
    
    df = pd.DataFrame(data)
    df.to_csv('expanded_dataset.csv', index=False)
    print(f"Generated {len(data)} educational records")
    return df

if __name__ == "__main__":
    generate_expanded_dataset()