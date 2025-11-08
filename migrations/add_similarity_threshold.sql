-- Add similarity threshold to match_documents function
-- This filters out irrelevant results below the threshold

DROP FUNCTION IF EXISTS match_documents(query_embedding vector, match_count integer);
DROP FUNCTION IF EXISTS match_documents(query_embedding vector, match_count integer, user_id integer);
DROP FUNCTION IF EXISTS match_documents(query_embedding vector, user_id integer, match_count integer);

-- Create new function with similarity threshold
CREATE OR REPLACE FUNCTION match_documents (
  query_embedding vector(1536),
  user_id int4,
  match_count int DEFAULT 5,
  similarity_threshold float DEFAULT 0.5  -- Only return results above this similarity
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
  WHERE 
    (document_chunks.metadata->>'user_id') = user_id::text
    AND (1 - (document_chunks.embedding <=> query_embedding)) >= similarity_threshold
  ORDER BY document_chunks.embedding <=> query_embedding
  LIMIT match_count;
END;
$$;
