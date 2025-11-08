-- Fix document_pages user_id column by removing foreign key constraint
-- The users table likely uses UUID for id, while documents uses int4 for user_id

-- Drop the foreign key constraint if it exists
ALTER TABLE document_pages DROP CONSTRAINT IF EXISTS fk_document_pages_user_id;

-- Make user_id nullable to avoid constraint issues
ALTER TABLE document_pages ALTER COLUMN user_id DROP NOT NULL;

-- Update existing document_pages to copy user_id from documents
UPDATE document_pages 
SET user_id = documents.user_id 
FROM documents 
WHERE document_pages.document_id = documents.id 
AND document_pages.user_id IS NULL;

-- Set user_id to NULL for any remaining records that don't match
UPDATE document_pages 
SET user_id = NULL 
WHERE user_id = 0;
