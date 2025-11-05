-- Check database table sizes in MB

-- Get size of all tables in your database
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS total_size,
    pg_total_relation_size(schemaname||'.'||tablename) AS size_bytes
FROM pg_tables 
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

-- Get specific sizes for your document tables
SELECT 
    'document_chunks' as table_name,
    pg_size_pretty(pg_total_relation_size('document_chunks')) AS total_size,
    pg_total_relation_size('document_chunks') / (1024*1024) AS size_mb
UNION ALL
SELECT 
    'document_pages' as table_name,
    pg_size_pretty(pg_total_relation_size('document_pages')) AS total_size,
    pg_total_relation_size('document_pages') / (1024*1024) AS size_mb
UNION ALL
SELECT 
    'documents' as table_name,
    pg_size_pretty(pg_total_relation_size('documents')) AS total_size,
    pg_total_relation_size('documents') / (1024*1024) AS size_mb
ORDER BY size_mb DESC;

-- Get total database size
SELECT 
    'Total Database' as name,
    pg_size_pretty(pg_database_size(current_database())) AS total_size,
    pg_database_size(current_database()) / (1024*1024) AS size_mb;
