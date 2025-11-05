-- Enable pgvector extension if not already enabled
CREATE EXTENSION IF NOT EXISTS vector;

-- Documents table (main metadata)
CREATE TABLE IF NOT EXISTS documents (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  file_name text NOT NULL,
  storage_path text NOT NULL,
  storage_url text NOT NULL,
  total_pages int NOT NULL,
  user_id int4 NOT NULL,
  created_at timestamp with time zone DEFAULT now()
);

-- Document pages table (base64 images)
CREATE TABLE IF NOT EXISTS document_pages (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  document_id uuid NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  page_number int NOT NULL,
  base64_image text NOT NULL,
  created_at timestamp with time zone DEFAULT now(),
  UNIQUE(document_id, page_number)
);

-- Document chunks table (LangChain SupabaseVectorStore compatible)
-- This follows the LangChain Supabase integration schema
CREATE TABLE IF NOT EXISTS document_chunks (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  content text NOT NULL,
  metadata jsonb,
  embedding vector(1536)
);

-- Create match_documents function for LangChain similarity search
CREATE OR REPLACE FUNCTION match_documents (
  query_embedding vector(1536),
  match_count int DEFAULT 5
) RETURNS TABLE (
  id uuid,
  content text,
  metadata jsonb,
  embedding vector(1536),
  similarity float
)
LANGUAGE plpgsql
AS $$
#variable_conflict use_column
BEGIN
  RETURN QUERY
  SELECT
    id,
    content,
    metadata,
    embedding,
    1 - (document_chunks.embedding <=> query_embedding) AS similarity
  FROM document_chunks
  ORDER BY document_chunks.embedding <=> query_embedding
  LIMIT match_count;
END;
$$;

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_documents_user_id ON documents(user_id);
CREATE INDEX IF NOT EXISTS idx_document_pages_document_id ON document_pages(document_id, page_number);
CREATE INDEX IF NOT EXISTS idx_document_chunks_metadata ON document_chunks USING gin(metadata jsonb_path_ops);
CREATE INDEX IF NOT EXISTS idx_document_chunks_embedding ON document_chunks USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);

-- Note: RLS (Row Level Security) is NOT enabled since we use custom JWT authentication
-- Access control is handled at the API level in FastAPI endpoints
