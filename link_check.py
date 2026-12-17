"""Check HOVALO Link MCP handshake and tool discovery, without tool calls."""
import json
import os
import sys
import urllib.error
import urllib.request

URL = "https://hovalolink.ru/mcp"
VERSION = "2025-03-26"
MAX_BODY = 1024 * 1024

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def matching_result(response, request_id):
    media = response.headers.get_content_type()
    if media == "application/json":
        data = response.read(MAX_BODY + 1)
        if len(data) > MAX_BODY:
            raise ValueError("Oversized response")
        message = json.loads(data)
    elif media == "text/event-stream":
        lines = []
        size = 0
        while raw := response.readline(MAX_BODY + 1):
            size += len(raw)
            if size > MAX_BODY:
                raise ValueError("Oversized event stream")
            line = raw.rstrip(b"\r\n")
            if line.startswith(b"data:"):
                lines.append(line[5:].lstrip(b" "))
            elif not line and lines:
                message = json.loads(b"\n".join(lines))
                if message.get("id") == request_id:
                    break
                lines.clear()
        else:
            raise ValueError("No matching MCP response")
    else:
        raise ValueError("Unexpected response type")
    if message.get("jsonrpc") != "2.0" or message.get("id") != request_id:
        raise ValueError("Invalid MCP response")
    if "error" in message:
        raise ValueError("MCP server returned an error")
    return message["result"]

def discover(token, opener=None):
    if not token or any(ord(char) < 33 or ord(char) > 126 for char in token):
        raise ValueError("Set HOVALO_LINK_MCP_TOKEN to a valid token")
    opener = opener or urllib.request.build_opener(NoRedirect())
    headers = {
        "Authorization": "Bearer " + token,
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }

    def send(method, request_id=None, params=None):
        data = {"jsonrpc": "2.0", "method": method}
        if request_id is not None:
            data["id"] = request_id
        if params is not None:
            data["params"] = params
        request = urllib.request.Request(
            URL, data=json.dumps(data).encode(), headers=headers, method="POST"
        )
        with opener.open(request, timeout=15) as result:
            if request_id == 1:
                session = result.headers.get("Mcp-Session-Id")
                if session:
                    if any(ord(c) < 33 or ord(c) > 126 for c in session):
                        raise ValueError("Invalid MCP session identifier")
                    headers["Mcp-Session-Id"] = session
            if request_id is not None:
                return matching_result(result, request_id)
            if result.status not in (200, 202, 204):
                raise ValueError("MCP notification was not accepted")
        return None

    hello = send("initialize", 1, {
        "protocolVersion": VERSION,
        "capabilities": {},
        "clientInfo": {"name": "hovalo-link-check", "version": "0.1.0"},
    })
    version = hello.get("protocolVersion")
    if version not in {"2025-03-26", "2025-06-18", "2025-11-25"}:
        raise ValueError("Unsupported MCP protocol version")
    headers["MCP-Protocol-Version"] = version
    send("notifications/initialized")
    tools = send("tools/list", 2)["tools"]
    if not isinstance(tools, list):
        raise ValueError("Invalid MCP tool list")
    return len(tools)

if __name__ == "__main__":
    try:
        count = discover(os.environ.get("HOVALO_LINK_MCP_TOKEN", ""))
        print(f"MCP handshake passed. Tools on first page: {count}. No tools called.")
    except urllib.error.HTTPError as error:
        print(f"MCP HTTP {error.code}. No tools called.", file=sys.stderr)
        sys.exit(1)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        print("MCP connection check failed. Verify the token and endpoint.", file=sys.stderr)
        sys.exit(1)
