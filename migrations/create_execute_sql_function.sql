-- Create a function to execute arbitrary SQL queries (read-only only)
-- This enables the database subagent to run dynamic SELECT queries

CREATE OR REPLACE FUNCTION execute_sql(query_text TEXT)
RETURNS TABLE(
    result JSONB
)
LANGUAGE plpgsql
SECURITY DEFINER
AS $$
DECLARE
    query_result RECORD;
    json_result JSONB;
    error_message TEXT;
BEGIN
    -- Validate that this is a SELECT query (basic check)
    IF NOT UPPER(LEFT(TRIM(query_text), 6)) = 'SELECT' THEN
        RETURN QUERY SELECT jsonb_build_object(
            'error', 'Only SELECT queries are allowed',
            'query', query_text
        )::JSONB;
        RETURN;
    END IF;
    
    BEGIN
        -- Execute the dynamic query and convert each row to JSON
        FOR query_result IN EXECUTE query_text LOOP
            RETURN QUERY SELECT to_jsonb(query_result)::JSONB;
        END LOOP;
        
    EXCEPTION WHEN OTHERS THEN
        -- Return error information if query fails
        error_message := SQLERRM;
        RETURN QUERY SELECT jsonb_build_object(
            'error', error_message,
            'query', query_text
        )::JSONB;
    END;
    
    RETURN;
END;
$$;

-- Grant execute permission to authenticated users
-- Adjust the role name based on your Supabase setup
GRANT EXECUTE ON FUNCTION execute_sql TO authenticated;
GRANT EXECUTE ON FUNCTION execute_sql TO service_role;
