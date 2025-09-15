# CSRD Document Search MCP Server

This MCP server provides document search capabilities for the Vreugdenhil CSRD backend, integrating with Azure AI Search to enable semantic search across uploaded documents, presentations, and emails.

## Overview

The MCP (Model Context Protocol) server exposes four main tools that the chat agent can use to search for relevant information:

1. **search_emails** - Search email content (MSG files)
2. **search_documents** - Search documents (PDF, DOCX files)  
3. **search_presentations** - Search presentations (PPTX files)
4. **search_all_content** - Search across all content types

## Architecture

```
Chat Agent (main backend)
    ↓ HTTP calls
MCP Server (port 8001)
    ↓ Azure SDK
Azure AI Search Service
    ↓ Search queries
Indexed Documents
```

## Installation & Setup

### 1. Dependencies

The required dependencies are already included in `requirements.txt`:
- `fastmcp==0.5.0` - MCP server framework
- `azure-search-documents==11.4.0` - Azure Search SDK

Install with:
```bash
pip install -r requirements.txt
```

### 2. Environment Variables

Ensure these environment variables are set in your `.env` file:

```env
# Azure Search Service (required - no defaults)
AZURE_SEARCH_ENDPOINT=https://your-search-service.search.windows.net
AZURE_SEARCH_API_KEY=your_search_api_key
AZURE_SEARCH_INDEX_NAME=your_index_name

# MCP Server Configuration
MCP_SERVER_URL=http://localhost:8001
MCP_SERVER_PORT=8001

# Search Configuration (optional - has defaults)
SEARCH_MAX_RESULTS=10
SEARCH_MIN_SCORE_THRESHOLD=2.0
LOG_LEVEL=INFO
```

### 3. Starting the MCP Server

Start the server using the startup script:

```bash
python mcp_server/start_server.py --port 8001
```

Or start with custom options:
```bash
python mcp_server/start_server.py --host 0.0.0.0 --port 8001 --debug
```

### 4. Testing the Server

Test the server functionality:

```bash
# Health check only
python test_mcp_server.py --health-only

# Full tool testing
python test_mcp_server.py --url http://localhost:8001
```

## Tool Specifications

### search_emails

Searches indexed email content (MSG files).

**Parameters:**
- `query` (string, required): Natural language search query
- `workspace` (string, optional): Workspace/index to search (default: "vreugdenhil-csrd")
- `max_results` (integer, optional): Maximum results to return (default: 10)

**Returns:**
```json
{
  "results": [
    {
      "content": "Email content snippet...",
      "title": "Email subject or filename",
      "chunk_id": "unique_chunk_identifier", 
      "score": 0.85,
      "filepath": "path/to/email.msg"
    }
  ],
  "search_metadata": {
    "query": "original query",
    "total_found": 5
  }
}
```

### search_documents

Searches indexed documents (PDF and DOCX files).

**Parameters:** Same as search_emails

**Returns:** Same structure as search_emails

### search_presentations

Searches indexed presentations (PPTX files).

**Parameters:** Same as search_emails  

**Returns:** Same structure as search_emails

### search_all_content

Searches all indexed content without type filtering.

**Parameters:** Same as search_emails

**Returns:** Same structure as search_emails

## Integration with Chat Agent

The chat agent calls the MCP server tools via HTTP POST requests:

```python
# Example call from chat agent
payload = {
    "arguments": {
        "query": "sustainability reporting requirements",
        "workspace": "vreugdenhil-csrd",
        "max_results": 10
    }
}

response = requests.post(
    f"{mcp_server_url}/tools/search_documents",
    json=payload,
    timeout=30
)
```

## Azure Search Integration

The MCP server uses Azure AI Search semantic search with the following features:

- **Semantic Search**: Uses Azure's semantic configuration for better relevance
- **File Type Filtering**: Applies filters based on `file_type` field in the index
- **Score Thresholding**: Filters results by minimum score threshold
- **Result Ranking**: Results are ranked by reranker score or search score

### Expected Index Schema

The Azure Search index should contain these fields:
- `content` - The main text content
- `title` - Document title or subject
- `file_type` - Document type (email, document, presentation)
- `metadata_storage_name` - Original filename
- `metadata_storage_path` - Storage path
- `chunk_id` - Unique identifier for content chunks

## Error Handling

The server handles various error scenarios:

1. **Azure Search Errors**: Connection issues, authentication failures
2. **Missing Parameters**: Invalid or missing query parameters
3. **Search Failures**: Index issues, malformed queries
4. **Timeout Issues**: Long-running search operations

All errors are logged and returned in a consistent format:

```json
{
  "results": [],
  "search_metadata": {
    "query": "original query",
    "error": "error description",
    "total_found": 0
  }
}
```

## Development

### Running in Development

For development, start the server with debug logging:

```bash
export LOG_LEVEL=DEBUG
python mcp_server/start_server.py --debug
```

### Testing Individual Tools

Use the test script to verify specific tools:

```bash
python test_mcp_server.py
```

### Adding New Tools

To add new search tools:

1. Add a new function decorated with `@mcp.tool()` in `mcp_server/server.py`
2. Implement the search logic in `AzureSearchService`
3. Update the chat agent's tool definitions in `_prepare_mcp_tools()`

## Monitoring & Logging

The server logs all operations with configurable log levels:

- **INFO**: Normal operations, search requests, results counts
- **DEBUG**: Detailed request/response information
- **ERROR**: Failures, exceptions, connection issues

Log format: `timestamp - logger_name - level - message`

## Security Considerations

- The MCP server runs on localhost by default
- Azure Search credentials are required for operation
- No authentication is implemented on the MCP server itself
- Network access should be restricted to the main backend application

## Performance

- Default timeout: 30 seconds for search operations
- Maximum results per search: Configurable (default: 10)
- Minimum score threshold: Configurable (default: 2.0)
- Search client connection pooling handled by Azure SDK
