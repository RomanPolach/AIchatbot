-- Add user_id column to document_pages table
ALTER TABLE document_pages ADD COLUMN IF NOT EXISTS user_id int4 NOT NULL DEFAULT 0;

-- Add index for performance
CREATE INDEX IF NOT EXISTS idx_document_pages_user_id ON document_pages(user_id);

-- Update existing document_pages to copy user_id from documents
UPDATE document_pages 
SET user_id = documents.user_id 
FROM documents 
WHERE document_pages.document_id = documents.id;

-- Add foreign key constraint
ALTER TABLE document_pages 
ADD CONSTRAINT fk_document_pages_user_id 
FOREIGN KEY (user_id) REFERENCES users(id);
