-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Table to store conversation logs
CREATE TABLE IF NOT EXISTS conversation_history (
    id SERIAL PRIMARY KEY,
    session_id TEXT NOT NULL,
    role TEXT NOT NULL, -- 'user' or 'assistant'
    content TEXT NOT NULL,
    embedding vector(768), -- Embedding size for text-embedding-004 is 768
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Index for vector search (IVFFlat or HNSW)
CREATE INDEX ON conversation_history USING hnsw (embedding vector_cosine_ops);
