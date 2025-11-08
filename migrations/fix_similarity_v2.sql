-- Fix similarity calculation - cosine distance is in range [0, 2]
-- Cosine similarity should be: 1 - (cosine_distance / 2)
-- This gives range [0, 1] where 1 is identical and 0 is opposite

DROP FUNCTION IF EXISTS match_documents(query_embedding vector, match_count integer);
DROP FUNCTION IF EXISTS match_documents(query_embedding vector, match_count integer, user_id integer);
DROP FUNCTION IF EXISTS match_documents(query_embedding vector, user_id integer, match_count integer);

CREATE OR REPLACE FUNCTION match_documents (
  query_embedding vector(1536),
  user_id int4,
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
    document_chunks.id,
    document_chunks.content,
    document_chunks.metadata,
    document_chunks.embedding,
    1 - ((document_chunks.embedding <=> query_embedding) / 2) AS similarity  -- Correct formula
  FROM document_chunks
  WHERE (document_chunks.metadata->>'user_id') = user_id::text
  ORDER BY document_chunks.embedding <=> query_embedding
  LIMIT match_count;
END;
$$;
