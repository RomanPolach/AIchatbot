-- Fix match_documents function to match LangChain SupabaseVectorStore expectations
-- The first column should be bigint, not uuid

DROP FUNCTION IF EXISTS match_documents;

CREATE OR REPLACE FUNCTION match_documents (
  query_embedding vector(1536),
  filter jsonb DEFAULT '{}'
) RETURNS TABLE (
  id bigint,  -- Changed from uuid to bigint
  content text,
  metadata jsonb,
  similarity float
)
LANGUAGE plpgsql
AS $$
#variable_conflict use_column
BEGIN
  RETURN QUERY
  SELECT
    id::bigint,  -- Cast uuid to bigint
    content,
    metadata,
    1 - (document_chunks.embedding <=> query_embedding) AS similarity
  FROM document_chunks
  WHERE metadata @> filter
  ORDER BY document_chunks.embedding <=> query_embedding
  LIMIT 20;
END;
$$;

-- Alternative: If you want to keep uuid as id, try this version instead:
/*
DROP FUNCTION IF EXISTS match_documents;

CREATE OR REPLACE FUNCTION match_documents (
  query_embedding vector(1536),
  filter jsonb DEFAULT '{}'
) RETURNS TABLE (
  id uuid,
  content text,
  metadata jsonb,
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
    1 - (document_chunks.embedding <=> query_embedding) AS similarity
  FROM document_chunks
  WHERE metadata @> filter
  ORDER BY document_chunks.embedding <=> query_embedding
  LIMIT 20;
END;
$$;
*/
