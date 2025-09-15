#!/usr/bin/env python3
"""
Startup script for the CSRD Document Search MCP Server
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import server
from mcp_server.server import mcp

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Start CSRD Document Search MCP Server")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind to")
    parser.add_argument("--debug", action="store_true", help="Enable debug mode")
    
    args = parser.parse_args()
    
    print(f"Starting CSRD Document Search MCP Server on {args.host}:{args.port}")
    print("Available tools: search_emails, search_documents, search_presentations, search_all_content")
    
    try:
        mcp.run(transport="http", host=args.host, port=args.port)
    except KeyboardInterrupt:
        print("\nServer stopped by user")
    except Exception as e:
        print(f"Server failed to start: {e}")
        sys.exit(1)
