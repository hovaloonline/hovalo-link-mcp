import io
import json
import unittest
from email.message import Message
from urllib.error import HTTPError

import link_check

class Response(io.BytesIO):
    def __init__(self, value=b"", media="application/json", status=200):
        super().__init__(value)
        self.headers = Message()
        self.headers["Content-Type"] = media
        self.status = status

def reply(id_, result):
    return Response(json.dumps({"jsonrpc": "2.0", "id": id_, "result": result}).encode())

class Fake:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.requests = []
    def open(self, request, timeout):
        self.requests.append((request, json.loads(request.data)))
        response = next(self.responses)
        if isinstance(response, Exception):
            raise response
        return response

class CheckTest(unittest.TestCase):
    def test_only_discovery_and_preserve_session(self):
        hello = reply(1, {"protocolVersion": link_check.VERSION})
        hello.headers["Mcp-Session-Id"] = "mock-session"
        fake = Fake([hello, Response(status=202), reply(2, {"tools": [{"name": "example"}]})])
        self.assertEqual(link_check.discover("test-token", fake), 1)
        self.assertEqual([body["method"] for _, body in fake.requests],
                         ["initialize", "notifications/initialized", "tools/list"])
        headers = dict(fake.requests[-1][0].header_items())
        self.assertEqual(headers["Mcp-session-id"], "mock-session")
        self.assertEqual(headers["Mcp-protocol-version"], link_check.VERSION)

    def test_denial_stops_without_tool_calls(self):
        fake = Fake([HTTPError(link_check.URL, 401, "Unauthorized", None, None)])
        with self.assertRaises(HTTPError):
            link_check.discover("test-token", fake)
        self.assertEqual(len(fake.requests), 1)

    def test_stream(self):
        body = b'data: {"jsonrpc":"2.0","id":2,"result":{"tools":[]}}\n\n'
        self.assertEqual(link_check.matching_result(Response(body, "text/event-stream"), 2),
                         {"tools": []})

    def test_empty_token_never_contacts_server(self):
        fake = Fake([])
        with self.assertRaises(ValueError):
            link_check.discover("", fake)
        self.assertEqual(fake.requests, [])
