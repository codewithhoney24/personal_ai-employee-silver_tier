"""
mcp_client.py - MCP Client for calling MCP servers

Usage:
    # Call a tool
    python scripts/mcp_client.py call -t send_email -p '{"to": "test@example.com", "subject": "Hi", "body": "Hello"}'
    
    # List available tools
    python scripts/mcp_client.py tools
"""

import sys
import json
import os

# Add scripts directory to path
sys.path.insert(0, str(os.path.dirname(os.path.abspath(__file__))))


def call_tool(server_module: str, tool: str, params: dict):
    """Call a tool on an MCP server."""
    try:
        # Import the server module
        module = __import__(server_module, fromlist=[''])
        
        # Create server instance
        server = module.EmailMCPServer()
        
        # Handle request
        request = {'tool': tool, 'params': params}
        result = module.handle_request(server, request)
        
        # Print result
        print(json.dumps(result, indent=2))
        
        return result
        
    except Exception as e:
        error_result = {'success': False, 'error': str(e)}
        print(json.dumps(error_result, indent=2))
        return error_result


def list_tools(server_module: str):
    """List available tools from an MCP server."""
    tools = {
        'send_email': {
            'description': 'Send an email',
            'parameters': {
                'to': 'Recipient email address',
                'subject': 'Email subject',
                'body': 'Email body text',
                'cc': 'CC email address (optional)',
                'bcc': 'BCC email address (optional)',
                'attachments': 'List of file paths to attach (optional)'
            }
        },
        'draft_email': {
            'description': 'Create a draft email',
            'parameters': {
                'to': 'Recipient email address',
                'subject': 'Email subject',
                'body': 'Email body text'
            }
        },
        'list_emails': {
            'description': 'List recent emails',
            'parameters': {
                'max_results': 'Maximum number of emails to return (default: 10)',
                'query': 'Gmail search query (optional)'
            }
        },
        'mark_read': {
            'description': 'Mark an email as read',
            'parameters': {
                'message_id': 'Gmail message ID to mark as read'
            }
        }
    }
    
    print("Available Tools:")
    print("=" * 60)
    for name, info in tools.items():
        print(f"\n{name}:")
        print(f"  Description: {info['description']}")
        print("  Parameters:")
        for param, desc in info['parameters'].items():
            print(f"    - {param}: {desc}")


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python scripts/mcp_client.py call -t <tool> -p '<params>'")
        print("  python scripts/mcp_client.py tools")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == 'call':
        # Parse arguments
        tool = None
        params_json = '{}'
        
        i = 2
        while i < len(sys.argv):
            if sys.argv[i] == '-t' and i + 1 < len(sys.argv):
                tool = sys.argv[i + 1]
                i += 2
            elif sys.argv[i] == '-p' and i + 1 < len(sys.argv):
                params_json = sys.argv[i + 1]
                i += 2
            else:
                i += 1
        
        if not tool:
            print("Error: -t <tool> is required")
            sys.exit(1)
        
        try:
            params = json.loads(params_json)
        except json.JSONDecodeError as e:
            print(f"Error parsing params: {e}")
            sys.exit(1)
        
        call_tool('email_mcp_server', tool, params)
    
    elif command == 'tools':
        list_tools('email_mcp_server')
    
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)


if __name__ == '__main__':
    main()
