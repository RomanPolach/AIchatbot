from langchain.tools import tool
from app.db.supabase import get_supabase
from typing import List, Dict, Any, Optional
import sqlparse
import re

def validate_select_query(query: str, allowed_tables: List[str] = None) -> tuple[bool, str]:
    """
    Validate that query is a SELECT statement.
    Returns (is_valid, error_message)
    """
    try:
        # Parse the SQL
        parsed = sqlparse.parse(query)
        if not parsed:
            return False, "Invalid SQL syntax"
        
        statement = parsed[0]
        
        # Check it's a SELECT statement
        if statement.get_type() != 'SELECT':
            return False, "Only SELECT queries are allowed"
        
        # No table restrictions - if Supabase allows access, it's permitted
        return True, ""
        
    except Exception as e:
        return False, f"SQL validation error: {str(e)}"

def extract_table_names(statement) -> List[str]:
    """Extract table names from a parsed SQL statement"""
    tables = []
    
    # Simple regex-based extraction for FROM and JOIN clauses
    tokens = str(statement).upper()
    
    # Find FROM clause
    from_match = re.search(r'FROM\s+(\w+)', tokens)
    if from_match:
        tables.append(from_match.group(1))
    
    # Find JOIN clauses
    join_matches = re.findall(r'JOIN\s+(\w+)', tokens)
    tables.extend(join_matches)
    
    return list(set(tables))  # Remove duplicates

@tool
def get_database_schema() -> str:
    """
    Get the schema information for allowed database tables including columns, types, and relationships.
    Returns structured information about the database that can be used to construct queries.
    """
    try:
        supabase = get_supabase()
        
        # Use Supabase client's internal session to call OpenAPI endpoint
        supabase_url = supabase.supabase_url
        openapi_url = f"{supabase_url}/rest/v1/"
        
        # Use the client's internal session for the request
        session = supabase.postgrest.session
        
        response = session.get(openapi_url)
        
        if response.status_code != 200:
            return f"Failed to access OpenAPI endpoint: {response.status_code} - {response.text}"
        
        openapi_spec = response.json()
        
        schema_info = []
        schema_info.append("=== DATABASE SCHEMA ===\n")
        schema_info.append("Schema retrieved from live database\n")
        schema_info.append("=" * 50 + "\n")
        
        # Extract table definitions from OpenAPI spec
        if "definitions" in openapi_spec:
            for table_name, table_def in openapi_spec["definitions"].items():
                # Skip internal/system tables
                if table_name.startswith("pg_") or table_name.startswith("information_"):
                    continue
                
                schema_info.append(f"\n--- TABLE: {table_name} ---")
                
                # Get description
                description = table_def.get("description", f"Table: {table_name}")
                schema_info.append(f"Description: {description}")
                
                # Get columns from properties
                if "properties" in table_def:
                    schema_info.append("Columns:")
                    for col_name, col_def in table_def["properties"].items():
                        col_type = col_def.get("type", "unknown")
                        col_format = col_def.get("format", "")
                        col_desc = col_def.get("description", "")
                        
                        type_info = col_type
                        if col_format:
                            type_info += f" ({col_format})"
                        if col_desc:
                            type_info += f" - {col_desc}"
                        
                        # Check if it's a primary key (simplified check)
                        pk_info = ""
                        if col_name in ['id']:
                            pk_info = " (PRIMARY KEY)"
                        
                        schema_info.append(f"  - {col_name}: {type_info}{pk_info}")
                else:
                    schema_info.append("Columns: Unable to retrieve column information")
        
        # Add usage notes
        schema_info.append("\n--- USAGE NOTES ---")
        schema_info.append("- All timestamp columns are in UTC")
        schema_info.append("- UUID columns use gen_random_uuid() as default")
        schema_info.append("- Use execute_query_tool to run SELECT queries on these tables")
        
        return "\n".join(schema_info)
        
    except Exception as e:
        return f"Error retrieving database schema: {str(e)}"

@tool
def execute_query_tool(query: str) -> str:
    """
    Execute a SELECT query on the database and return the results.
    Only SELECT queries are allowed for safety. Query will be validated before execution.
    
    Args:
        query: The SQL SELECT query to execute
        
    Examples:
        - "SELECT COUNT(*) FROM users"
        - "SELECT title, created_at FROM posts ORDER BY created_at DESC LIMIT 5"
        - "SELECT file_name, total_pages FROM documents WHERE user_id = 123"
    """
    try:
        # Validate the query
        is_valid, error_message = validate_select_query(query)
        if not is_valid:
            return f"Query validation failed: {error_message}"
        
        supabase = get_supabase()
        
        # Execute the query using the RPC function
        response = supabase.rpc("execute_sql", {"query_text": query}).execute()
        
        if not response.data:
            return "Query executed but returned no results."
        
        # Check if there was an error in the RPC response
        if response.data and isinstance(response.data, list) and len(response.data) > 0:
            first_result = response.data[0]
            if isinstance(first_result, dict):
                # Check if result contains an error (wrapped in result column)
                if 'result' in first_result:
                    result_data = first_result['result']
                    if isinstance(result_data, dict) and 'error' in result_data:
                        return f"SQL Error: {result_data['error']}\nQuery was: {result_data.get('query', query)}"
                # Check if result is directly an error object
                elif 'error' in first_result:
                    return f"SQL Error: {first_result['error']}\nQuery was: {first_result.get('query', query)}"
        
        # Format the results
        results = response.data
        if isinstance(results, list) and len(results) > 0:
            
            # Get column names from first row
            if isinstance(results[0], dict):
                # Handle case where results are wrapped in result column
                if 'result' in results[0]:
                    # Extract from result column
                    actual_results = [item['result'] for item in results]
                    return format_json_results(actual_results, query)
                else:
                    # Direct results
                    return format_query_results(results, f"query results")
            else:
                return f"Query returned: {results}"
        else:
            return f"Query returned: {results}"
        
    except Exception as e:
        return f"Error executing query: {str(e)}\n\nQuery was: {query}"

def format_json_results(data, query):
    """Format JSON results from execute_sql function"""
    if not data:
        return "No results found."
    
    # Get column names from first JSON object
    if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
        columns = list(data[0].keys())
        
        # Format as table
        output_parts = []
        output_parts.append(f"Query Results for: {query}")
        output_parts.append(f"Rows returned: {len(data)}")
        output_parts.append("-" * 80)
        
        # Header
        header = " | ".join(f"{col:20}" for col in columns)
        output_parts.append(header)
        output_parts.append("-" * len(header))
        
        # Data rows (limit to 50 for display)
        for row in data[:50]:
            values = []
            for col in columns:
                val = str(row.get(col, 'NULL'))
                values.append(f"{val}")
            output_parts.append(" | ".join(values))
        
        if len(data) > 50:
            output_parts.append(f"... and {len(data) - 50} more rows (truncated for display)")
        
        return "\n".join(output_parts)
    else:
        return f"Query returned: {data}"

def format_query_results(data, description):
    """Format query results in a readable table format"""
    if not data:
        return f"No results found for {description}."
    
    # Get column names from first row
    if isinstance(data, list) and len(data) > 0:
        columns = list(data[0].keys()) if isinstance(data[0], dict) else []
        
        # Format as table
        output_parts = []
        output_parts.append(f"Query Results for {description} ({len(data)} rows):")
        output_parts.append("-" * 60)
        
        # Header
        header = " | ".join(f"{col:15}" for col in columns)
        output_parts.append(header)
        output_parts.append("-" * len(header))
        
        # Data rows (limit to 20 for display)
        for row in data[:20]:
            if isinstance(row, dict):
                values = [str(row.get(col, 'NULL')) for col in columns]
                output_parts.append(" | ".join(f"{val}" for val in values))
        
        if len(data) > 20:
            output_parts.append(f"... and {len(data) - 20} more rows (truncated for display)")
        
        return "\n".join(output_parts)
    else:
        return f"Query returned: {data}"
