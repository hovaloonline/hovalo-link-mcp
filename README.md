# HOVALO Link MCP Client

Public client configuration and a read-only connection check for [HOVALO Link](https://hovalolink.ru/). This repository does not contain the device agent, server, private DirectLink profiles, or an installer. Publishing the client does not grant access to any device.

## Install in DeepSeek Harness Desktop

Open **Add plugin** and paste `github:hovaloonline/hovalo-link-mcp`.
The bundle uses the MCP client bundled with DeepSeek Harness Desktop 0.2.1-rc.3, not the newer MCP manager. It enables one HTTPS server named `hovalo-link-account`. This is separate from the local `hovalo-link` stdio server. Use the `hovalo-link-account` tools to verify access to devices enrolled in your account. Add a scoped HOVALO Link token to the Harness credential store as `HOVALO_LINK_MCP_TOKEN`; the bundle uses a credential reference, not a plaintext token. Without a valid credential, the bundle starts without making a network request. Restart Harness after adding or rotating the credential. For the first test use a read-only token.

## Install in OpenCode Desktop 2.6.3

Open **Add plugin** and paste:

```text
github:hovaloonline/hovalo-link-mcp
```

The command **HOVALO Link: Connection help** opens a session-side panel with setup instructions. The panel does not request permissions or make network calls.

Set `HOVALO_LINK_MCP_TOKEN` in the OpenCode server environment, then restart the server to apply it. The plugin registers the `hovalo-link` MCP entry but leaves it disabled without a token. It does not replace an existing entry with the same name. The package installs no dependencies, runs no install scripts, and does not dispatch device commands.

OpenCode 1 and Hermes do not use this package format; for Hermes see the native MCP settings below.

## Connect

Use the HOVALO Link HTTPS MCP endpoint `https://hovalolink.ru/mcp`. An authorized HOVALO Link token is required. Start with a separate token limited to reading a test device. Put it in the local environment as `HOVALO_LINK_MCP_TOKEN`; never commit it or paste it into a chat. Restart your client after setting the variable.

- **Hermes Agent:** merge `examples/hermes.yaml` into your Hermes configuration. Run `hermes mcp test hovalo-link` to check tool discovery.
- **OpenCode:** merge `examples/opencode.json` into your V2 project configuration. Do not overwrite your model or other MCP settings. Reopen the project and check the MCP connection.
- **Standalone check:** run `python link_check.py` with Python 3.10 or later. This negotiates the MCP session and calls `tools/list`; it does not call any device tool. Run `python -m unittest -v` for offline tests.

A successful tool list does not prove access to a particular device. Device enrollment and permission checks are handled by your HOVALO Link account. HTTP 401 or 403 indicates that authorized access has not been established. A server may offer write tools; enforce read-only access on the server when testing, not just in the agent prompt.

This is a client preview. It does not expose a server on the network, start an agent, or send requests to a model provider.
