"""
unreal_mcp_bridge.py - Bridges UnrealMCP's TCP socket to MCP stdio protocol.

The UnrealMCP plugin runs a TCP server on 127.0.0.1:55557 inside the UE editor.
This script acts as an MCP stdio server that forwards tool calls to that TCP socket.

Usage: python unreal_mcp_bridge.py
"""

import sys
import json
import socket

UNREAL_HOST = "127.0.0.1"
UNREAL_PORT = 55557

def send_to_unreal(command_type, params=None):
    """Send a command to the UnrealMCP TCP server and return the response."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10.0)
        sock.connect((UNREAL_HOST, UNREAL_PORT))

        msg = {"type": command_type}
        if params:
            msg["params"] = params

        sock.sendall((json.dumps(msg) + "\n").encode("utf-8"))

        # Read response
        data = b""
        while True:
            chunk = sock.recv(65536)
            if not chunk:
                break
            data += chunk
            if b"\n" in data:
                break

        sock.close()
        return json.loads(data.decode("utf-8").strip())
    except ConnectionRefusedError:
        return {"status": "error", "error": "Cannot connect to Unreal Editor on port 55557. Is the editor running with UnrealMCP plugin enabled?"}
    except socket.timeout:
        return {"status": "error", "error": "Timeout waiting for Unreal Editor response"}
    except Exception as e:
        return {"status": "error", "error": str(e)}


# MCP tool definitions
TOOLS = [
    {"name": "get_actors_in_level", "description": "List all actors in the current level", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "find_actors_by_name", "description": "Find actors matching a name pattern", "inputSchema": {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]}},
    {"name": "spawn_actor", "description": "Spawn an actor in the level", "inputSchema": {"type": "object", "properties": {"type": {"type": "string"}, "name": {"type": "string"}, "location": {"type": "object"}, "rotation": {"type": "object"}}, "required": ["type"]}},
    {"name": "delete_actor", "description": "Delete an actor by name", "inputSchema": {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]}},
    {"name": "set_actor_transform", "description": "Set actor position/rotation/scale", "inputSchema": {"type": "object", "properties": {"name": {"type": "string"}, "location": {"type": "object"}, "rotation": {"type": "object"}, "scale": {"type": "object"}}, "required": ["name"]}},
    {"name": "execute_python_command", "description": "Execute a Python command in the Unreal Editor", "inputSchema": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}},
    {"name": "get_output_log", "description": "Get recent output log entries", "inputSchema": {"type": "object", "properties": {"count": {"type": "integer"}}}},
    {"name": "execute_console_command", "description": "Execute an Unreal console command", "inputSchema": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}},
    {"name": "ping", "description": "Check if Unreal Editor is connected", "inputSchema": {"type": "object", "properties": {}}},
]


def handle_request(request):
    """Handle a JSON-RPC MCP request."""
    method = request.get("method", "")
    req_id = request.get("id")
    params = request.get("params", {})

    if method == "initialize":
        return {
            "jsonrpc": "2.0", "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "unrealMCP", "version": "1.0.0"}
            }
        }

    elif method == "notifications/initialized":
        return None  # No response for notifications

    elif method == "tools/list":
        return {
            "jsonrpc": "2.0", "id": req_id,
            "result": {"tools": TOOLS}
        }

    elif method == "tools/call":
        tool_name = params.get("name", "")
        tool_args = params.get("arguments", {})

        result = send_to_unreal(tool_name, tool_args if tool_args else None)

        if result.get("status") == "error":
            return {
                "jsonrpc": "2.0", "id": req_id,
                "result": {"content": [{"type": "text", "text": f"Error: {result.get('error', 'Unknown error')}"}], "isError": True}
            }
        else:
            return {
                "jsonrpc": "2.0", "id": req_id,
                "result": {"content": [{"type": "text", "text": json.dumps(result, indent=2)}]}
            }

    elif method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    else:
        return {
            "jsonrpc": "2.0", "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"}
        }


def main():
    """MCP stdio server main loop."""
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
            response = handle_request(request)
            if response is not None:
                sys.stdout.write(json.dumps(response) + "\n")
                sys.stdout.flush()
        except json.JSONDecodeError:
            pass
        except Exception as e:
            error_response = {
                "jsonrpc": "2.0", "id": None,
                "error": {"code": -32603, "message": str(e)}
            }
            sys.stdout.write(json.dumps(error_response) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
