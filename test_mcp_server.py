#!/usr/bin/env python3
"""
Test script for CSRD Document Search MCP Server
"""

import requests
import json
import sys
import time


def test_mcp_server(mcp_url: str = "http://localhost:8001"):
    """Test the MCP server tools"""
    
    print(f"Testing MCP server at {mcp_url}")
    
    # Test tools
    tools_to_test = [
        "search_emails",
        "search_documents", 
        "search_presentations",
        "search_all_content"
    ]
    
    test_query = "sustainability climate change"
    
    for tool_name in tools_to_test:
        print(f"\n--- Testing {tool_name} ---")
        
        try:
            payload = {
                "arguments": {
                    "query": test_query,
                    "workspace": "vreugdenhil-csrd",
                    "max_results": 5
                }
            }
            
            response = requests.post(
                f"{mcp_url}/tools/{tool_name}",
                json=payload,
                timeout=10
            )
            
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"Found {len(result.get('results', []))} results")
                
                # Print first result if available
                if result.get('results'):
                    first_result = result['results'][0]
                    print(f"First result title: {first_result.get('title', 'N/A')}")
                    print(f"First result score: {first_result.get('score', 'N/A')}")
                    content_preview = first_result.get('content', '')[:100]
                    print(f"Content preview: {content_preview}...")
            else:
                print(f"Error: {response.text}")
                
        except requests.RequestException as e:
            print(f"Request failed: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")


def check_server_health(mcp_url: str = "http://localhost:8001"):
    """Check if the MCP server is running"""
    
    try:
        # Try to access the server info endpoint
        response = requests.get(f"{mcp_url}/info", timeout=5)
        if response.status_code == 200:
            print("✓ MCP server is running")
            server_info = response.json()
            print(f"Server name: {server_info.get('name', 'Unknown')}")
            return True
        else:
            print(f"✗ MCP server returned status {response.status_code}")
            return False
            
    except requests.RequestException as e:
        print(f"✗ Cannot connect to MCP server: {e}")
        return False


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Test CSRD Document Search MCP Server")
    parser.add_argument("--url", default="http://localhost:8001", help="MCP server URL")
    parser.add_argument("--health-only", action="store_true", help="Only check server health")
    
    args = parser.parse_args()
    
    if args.health_only:
        if check_server_health(args.url):
            sys.exit(0)
        else:
            sys.exit(1)
    else:
        print("CSRD Document Search MCP Server Test")
        print("=" * 40)
        
        if check_server_health(args.url):
            print("\nTesting tools...")
            test_mcp_server(args.url)
        else:
            print("\nServer is not accessible. Make sure it's running with:")
            print("python mcp_server/start_server.py")
            sys.exit(1)
