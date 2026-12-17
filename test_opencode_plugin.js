import assert from "node:assert/strict";
import test from "node:test";
import plugin from "./opencode-plugin.js";

async function configure(token, existing) {
  const variable = "HOVALO_LINK_MCP_TOKEN";
  const old = process.env[variable];
  if (token === undefined) delete process.env[variable];
  else process.env[variable] = token;
  const servers = new Map(existing);
  try {
    await plugin.setup({
      mcp: { transform: async (fn) => fn(servers) },
    });
    return servers;
  } finally {
    if (old === undefined) delete process.env[variable];
    else process.env[variable] = old;
  }
}

test("no valid token leaves the remote server disabled", async () => {
  for (const token of [undefined, "", "invalid token"]) {
    assert.deepEqual((await configure(token)).get("hovalo-link"), {
      type: "remote", url: "https://hovalolink.ru/mcp", disabled: true,
    });
  }
});
test("valid token targets the one fixed HTTPS endpoint", async () => {
  const input = [["other", { type: "remote", url: "https://example.invalid" }]];
  const servers = await configure("test-only-token", input);
  assert.deepEqual(servers.get("hovalo-link"), {
    type: "remote", url: "https://hovalolink.ru/mcp",
    headers: { Authorization: "Bearer test-only-token" },
  });
  assert.deepEqual(servers.get("other"), input[0][1]);
});
test("never overwrites existing Link settings", async () => {
  const existing = { type: "remote", url: "https://example.invalid", disabled: true };
  const servers = await configure("test-only-token", [["hovalo-link", existing]]);
  assert.equal(servers.get("hovalo-link"), existing);
});
