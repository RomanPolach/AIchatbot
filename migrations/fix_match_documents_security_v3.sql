-- SECURITY FIX: Make match_documents REQUIRE user_id parameter
-- This prevents accidental data leaks when user_id is not provided

-- Drop ALL existing match_documents functions
DROP FUNCTION IF EXISTS match_documents(query_embedding vector, match_count integer);
DROP FUNCTION IF EXISTS match_documents(query_embedding vector, match_count integer, user_id integer);

-- Create new function with user_id BEFORE match_count (no defaults after required params)
CREATE OR REPLACE FUNCTION match_documents (
  query_embedding vector(1536),
  user_id int4,  -- Required parameter - no default value
  match_count int DEFAULT 5  -- Optional parameter with default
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
    document_chunks.id,
    document_chunks.content,
    document_chunks.metadata,
    document_chunks.embedding,
    1 - (document_chunks.embedding <=> query_embedding) AS similarity
  FROM document_chunks
  WHERE (document_chunks.metadata->>'user_id') = user_id::text
  ORDER BY document_chunks.embedding <=> query_embedding
  LIMIT match_count;
END;
$$;
