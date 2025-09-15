import logging
import sys
import os
from pathlib import Path
from typing import Dict, Any
from fastmcp import FastMCP

from azure_search_service import AzureSearchService
from search_models import MCPQueryResponse
from app_config import config

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger("mcp_server")

# Initialize MCP server
mcp = FastMCP(name="csrd_document_search", stateless_http=True)

# Initialize Azure Search Service
try:
    azure_search_service = AzureSearchService()
    logger.info("Azure Search Service initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize Azure Search Service: {e}")
    raise


@mcp.tool()
def search_emails(query: str, max_results: int = 10) -> Dict[str, Any]:
    """
    Searches indexed email content (MSG files) for information relevant to the query.
    
    Args:
        query: Natural language search query describing what information to find
        max_results: Maximum number of relevant email chunks to return (default: 10)
    
    Returns:
        Dict containing:
        - results: List of relevant email chunks with content and metadata
        - search_metadata: Information about the search execution with file_type=email filter
    """
    try:
        logger.info(f"Searching emails with query: '{query}', max_results: {max_results}")
        
        search_results = azure_search_service.search_emails(query, max_results)
        response = MCPQueryResponse.from_search_results(search_results)
        
        logger.info(f"Email search completed. Found {len(response.results)} results")
        return {"results": response.results, "search_metadata": response.search_metadata}
        
    except Exception as e:
        logger.error(f"Error searching emails: {e}")
        return {
            "results": [],
            "search_metadata": {"query": query, "error": str(e), "total_found": 0}
        }


@mcp.tool()
def search_documents(query: str, max_results: int = 10) -> Dict[str, Any]:
    """
    Searches indexed documents (PDF and DOCX files) for information relevant to the query.
    
    Args:
        query: Natural language search query describing what information to find
        max_results: Maximum number of relevant document chunks to return (default: 10)
    
    Returns:
        Dict containing:
        - results: List of relevant document chunks with content and metadata
        - search_metadata: Information about the search execution with file_type=document filter
    """
    try:
        logger.info(f"Searching documents with query: '{query}', max_results: {max_results}")
        
        search_results = azure_search_service.search_documents(query, max_results)
        response = MCPQueryResponse.from_search_results(search_results)
        
        logger.info(f"Document search completed. Found {len(response.results)} results")
        return {"results": response.results, "search_metadata": response.search_metadata}
        
    except Exception as e:
        logger.error(f"Error searching documents: {e}")
        return {
            "results": [],
            "search_metadata": {"query": query, "error": str(e), "total_found": 0}
        }


@mcp.tool()
def search_presentations(query: str, max_results: int = 10) -> Dict[str, Any]:
    """
    Searches indexed presentations (PPTX files) for information relevant to the query.
    
    Args:
        query: Natural language search query describing what information to find
        max_results: Maximum number of relevant presentation chunks to return (default: 10)
    
    Returns:
        Dict containing:
        - results: List of relevant presentation chunks with content and metadata
        - search_metadata: Information about the search execution with file_type=presentation filter
    """
    try:
        logger.info(f"Searching presentations with query: '{query}', max_results: {max_results}")
        
        search_results = azure_search_service.search_presentations(query, max_results)
        response = MCPQueryResponse.from_search_results(search_results)
        
        logger.info(f"Presentation search completed. Found {len(response.results)} results")
        return {"results": response.results, "search_metadata": response.search_metadata}
        
    except Exception as e:
        logger.error(f"Error searching presentations: {e}")
        return {
            "results": [],
            "search_metadata": {"query": query, "error": str(e), "total_found": 0}
        }


@mcp.tool()
def search_all_content(query: str, max_results: int = 10) -> Dict[str, Any]:
    """
    Searches all indexed content (documents, presentations, emails) for information relevant to the query.
    
    Args:
        query: Natural language search query describing what information to find
        max_results: Maximum number of relevant chunks to return (default: 10)
    
    Returns:
        Dict containing:
        - results: List of relevant chunks from all content types with metadata
        - search_metadata: Information about the search execution without type filtering
    """
    try:
        logger.info(f"Searching all content with query: '{query}', max_results: {max_results}")
        
        search_results = azure_search_service.search_all_content(query, max_results)
        response = MCPQueryResponse.from_search_results(search_results)
        
        logger.info(f"All content search completed. Found {len(response.results)} results")
        return {"results": response.results, "search_metadata": response.search_metadata}
        
    except Exception as e:
        logger.error(f"Error searching all content: {e}")
        return {
            "results": [],
            "search_metadata": {"query": query, "error": str(e), "total_found": 0}
        }


def health_check() -> Dict[str, Any]:
    """Health check endpoint for the MCP server"""
    try:
        # Test Azure Search connectivity
        test_results = azure_search_service.search_all_content("test", 1)
        return {
            "status": "healthy",
            "azure_search": "connected",
            "server_name": "csrd_document_search"
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "azure_search": "error",
            "error": str(e),
            "server_name": "csrd_document_search"
        }


if __name__ == "__main__":
    port = int(os.getenv("MCP_SERVER_PORT", 8000))
    logger.info(f"Starting CSRD Document Search MCP server on port {port}")
    logger.info("Available tools: search_emails, search_documents, search_presentations, search_all_content")
    
    try:
        mcp.run(transport="http", host="0.0.0.0", port=port)
    except Exception as e:
        logger.error(f"Failed to start MCP server: {e}")
        raise
