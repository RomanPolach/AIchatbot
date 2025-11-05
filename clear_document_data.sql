-- Delete all existing document data to re-upload with new schema (including page numbers)

-- Delete vector embeddings first (due to foreign key dependencies)
TRUNCATE TABLE document_chunks CASCADE;

-- Delete page images
TRUNCATE TABLE document_pages CASCADE;

-- Delete document metadata
TRUNCATE TABLE documents CASCADE;

-- Verify all tables are empty
SELECT 'document_chunks' as table_name, COUNT(*) as row_count FROM document_chunks
UNION ALL
SELECT 'document_pages', COUNT(*) FROM document_pages
UNION ALL
SELECT 'documents', COUNT(*) FROM documents;

-- Note: No sequence reset needed since tables use UUID with gen_random_uuid()
