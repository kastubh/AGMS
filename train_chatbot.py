import json
import joblib
import nltk
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics.pairwise import cosine_similarity

# Ensure NLTK data is downloaded (if needed for more advanced tokenization, 
# but here we use simple split or sklearn's built-in tokenization)
# nltk.download('punkt') 

def train_models():
    """
    Trains the Intent Classifier and prepares the FAQ retrieval model.
    Saves the trained models and data to disk.
    """
    print("Loading data...")
    with open('chatbot_data.json', 'r') as f:
        data = json.load(f)

    # --- 1. Train Intent Classifier ---
    print("Training Intent Classifier...")
    intent_patterns = []
    intent_tags = []
    
    for intent in data['intents']:
        for pattern in intent['patterns']:
            intent_patterns.append(pattern)
            intent_tags.append(intent['tag'])
    
    # Create a pipeline: TF-IDF Vectorizer -> Logistic Regression
    # We use TfidfVectorizer to convert text to numerical features.
    # LogisticRegression is a simple yet effective classifier for this scale.
    intent_model = make_pipeline(
        TfidfVectorizer(stop_words='english'),
        LogisticRegression(random_state=42)
    )
    
    intent_model.fit(intent_patterns, intent_tags)
    print(f"Intent Classifier trained on {len(intent_patterns)} patterns.")

    # --- 2. Prepare FAQ Retriever ---
    print("Preparing FAQ Retriever...")
    faq_questions = [item['question'] for item in data['faq']]
    faq_answers = [item['answer'] for item in data['faq']]
    
    # We just need the vectorizer for FAQs to compute cosine similarity at runtime
    faq_vectorizer = TfidfVectorizer(stop_words='english')
    faq_matrix = faq_vectorizer.fit_transform(faq_questions)
    
    print(f"FAQ Retriever prepared with {len(faq_questions)} FAQs.")

    # --- 3. Save Models ---
    print("Saving models to ml_models/...")
    joblib.dump(intent_model, 'ml_models/intent_model.pkl')
    joblib.dump(faq_vectorizer, 'ml_models/faq_vectorizer.pkl')
    joblib.dump(faq_matrix, 'ml_models/faq_matrix.pkl')
    joblib.dump(data, 'ml_models/chatbot_data.pkl') # Save raw data for response lookup
    
    print("All models saved successfully.")

if __name__ == "__main__":
    train_models()
