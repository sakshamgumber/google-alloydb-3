import os
import vertexai
from vertexai.generative_models import GenerativeModel, ChatSession
from vertexai.language_models import TextEmbeddingInput, TextEmbeddingModel
from sqlalchemy.orm import Session
from .database import ConversationHistory
from pgvector.sqlalchemy import Vector
from dotenv import load_dotenv

load_dotenv()

PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT")
LOCATION = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")

vertexai.init(project=PROJECT_ID, location=LOCATION)

# Initialize models
gen_model = GenerativeModel("gemini-1.5-flash")
embedding_model = TextEmbeddingModel.from_pretrained("text-embedding-004")

def get_embedding(text: str):
    """Generates embedding for a given text using Gemini Text Embedding model."""
    inputs = [TextEmbeddingInput(text, "RETRIEVAL_DOCUMENT")]
    embeddings = embedding_model.get_embeddings(inputs)
    return embeddings[0].values

def retrieve_relevant_history(db: Session, session_id: str, query_embedding: list, limit: int = 5):
    """Retrieves relevant past conversation snippets for a given session using vector similarity search."""
    # Vector similarity search using pgvector
    results = db.query(ConversationHistory).filter(
        ConversationHistory.session_id == session_id
    ).order_by(
        ConversationHistory.embedding.cosine_distance(query_embedding)
    ).limit(limit).all()
    
    # Sort results by chronological order for context consistency
    results.sort(key=lambda x: x.created_at)
    return results

def generate_response(db: Session, session_id: str, user_message: str):
    """Generates a personalized response using Gemini, considering past context."""
    # 1. Get embedding for current user message
    query_embedding = get_embedding(user_message)
    
    # 2. Retrieve relevant historical context
    history = retrieve_relevant_history(db, session_id, query_embedding)
    
    # 3. Format history for prompting
    context_parts = []
    for entry in history:
        context_parts.append(f"{entry.role.capitalize()}: {entry.content}")
    
    context_str = "\n".join(context_parts)
    
    # 4. Create prompt with history context
    system_instruction = (
        "You are a helpful customer support agent. Use the provided context from previous conversations "
        "to give personalized responses. Don't repeat what was already said if not necessary.\n\n"
        f"Context from past interactions:\n{context_str}"
    )
    
    prompt = f"User: {user_message}\nAssistant:"
    
    # 5. Generate response using Gemini
    response = gen_model.generate_content(
        [system_instruction, prompt]
    )
    
    assistant_message = response.text.strip()
    
    # 6. Save current interaction to AlloyDB
    # Save user message
    user_entry = ConversationHistory(
        session_id=session_id,
        role="user",
        content=user_message,
        embedding=query_embedding
    )
    db.add(user_entry)
    
    # Save assistant message
    assistant_embedding = get_embedding(assistant_message)
    assistant_entry = ConversationHistory(
        session_id=session_id,
        role="assistant",
        content=assistant_message,
        embedding=assistant_embedding
    )
    db.add(assistant_entry)
    
    db.commit()
    
    return assistant_message
