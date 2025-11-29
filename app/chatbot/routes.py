from flask import Blueprint, request, jsonify
import joblib
import os
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

# Define Blueprint
chatbot_bp = Blueprint('chatbot', __name__)

# Load Models (Global variables to load once)
# We use a try-except block to handle cases where models aren't trained yet.
try:
    base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../ml_models'))
    intent_model = joblib.load(os.path.join(base_path, 'intent_model.pkl'))
    faq_vectorizer = joblib.load(os.path.join(base_path, 'faq_vectorizer.pkl'))
    faq_matrix = joblib.load(os.path.join(base_path, 'faq_matrix.pkl'))
    chatbot_data = joblib.load(os.path.join(base_path, 'chatbot_data.pkl'))
    MODELS_LOADED = True
except Exception as e:
    print(f"Error loading chatbot models: {e}")
    MODELS_LOADED = False

@chatbot_bp.route('/api/chat', methods=['POST'])
def chat():
    """
    Endpoint to handle user chat messages.
    Expects JSON: { "message": "user message" }
    Returns JSON: { "reply": "bot reply", "intent": "intent_tag", "confidence": score }
    """
    if not MODELS_LOADED:
        return jsonify({
            "reply": "I am currently under maintenance. Please try again later.",
            "intent": "error",
            "confidence": 0.0
        }), 503

    data = request.get_json()
    user_message = data.get('message', '').strip()

    if not user_message:
        return jsonify({"reply": "Please say something!", "intent": "empty", "confidence": 0.0})

    # 1. Predict Intent
    # intent_model is a pipeline (Vectorizer + Classifier), so we pass raw text.
    predicted_intent = intent_model.predict([user_message])[0]
    # Get probability for confidence score
    probs = intent_model.predict_proba([user_message])[0]
    confidence = np.max(probs)

    # Threshold for low confidence (fallback)
    if confidence < 0.4:
        return jsonify({
            "reply": "I'm not sure I understand. You can ask about ordering, registration, or payment.",
            "intent": "fallback",
            "confidence": confidence
        })

    # 2. Handle Specific Intents
    # If intent is 'general_faq' (or we treat all non-greeting intents as potential FAQs if needed),
    # but here we have specific tags.
    
    # Check if the intent has a canned response
    response_text = ""
    for intent in chatbot_data['intents']:
        if intent['tag'] == predicted_intent:
            import random
            response_text = random.choice(intent['responses'])
            break
    
    # If the intent suggests looking up an FAQ (e.g., if we had a specific 'faq' intent),
    # or if we want to double-check against FAQs if the intent response is generic.
    # For this simple project, let's say if the intent is NOT found in canned responses 
    # OR if we want to support direct FAQ matching for complex queries:
    
    # Let's add a logic: If intent is 'order_help' or 'payment_help' etc, we return the canned response.
    # But if the user asks a specific question that matches an FAQ better, we should probably check that.
    # For simplicity:
    # - If intent confidence is high and it's a "conversational" intent (greeting, goodbye, thanks), use canned.
    # - If it's a "help" intent, we can also try to find a specific FAQ if the canned response is too generic.
    # - Let's stick to the plan: Intent -> Canned Response. 
    # - BUT, if the intent is not one of the conversational ones, let's ALSO check FAQ similarity 
    #   and if an FAQ match is very strong, prefer that.
    
    # FAQ Matching
    user_vec = faq_vectorizer.transform([user_message])
    similarities = cosine_similarity(user_vec, faq_matrix).flatten()
    best_faq_idx = np.argmax(similarities)
    best_faq_score = similarities[best_faq_idx]

    # If FAQ match is strong (> 0.6), override intent response or use it if intent was vague
    if best_faq_score > 0.6:
        response_text = chatbot_data['faq'][best_faq_idx]['answer']
        predicted_intent = "faq_match"
        confidence = best_faq_score

    return jsonify({
        "reply": response_text,
        "intent": predicted_intent,
        "confidence": float(confidence)
    })
