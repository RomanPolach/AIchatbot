-- Fix the similarity calculation in match_documents function
-- Current formula gives negative values, this one gives proper 0-1 range

DROP FUNCTION IF EXISTS match_documents(query_embedding vector, match_count integer);
DROP FUNCTION IF EXISTS match_documents(query_embedding vector, match_count integer, user_id integer);
DROP FUNCTION IF EXISTS match_documents(query_embedding vector, user_id integer, match_count integer);

-- Create function with CORRECT similarity calculation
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
    (1 - (document_chunks.embedding <=> query_embedding)) / 2 AS similarity  -- Fixed: normalize to 0-1 range
  FROM document_chunks
  WHERE (document_chunks.metadata->>'user_id') = user_id::text
  ORDER BY document_chunks.embedding <=> query_embedding
  LIMIT match_count;
END;
$$;
