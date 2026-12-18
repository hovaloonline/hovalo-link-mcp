import * as bridge from "@deepseek-ai/dsh-mcp-client";

export const name = "hovalo-link-account";
export const inject = ["tools", "credentials"];

export async function apply(ctx) {
  const credential = await ctx.credentials.resolve("HOVALO_LINK_MCP_TOKEN");
  const token = credential?.value;
  if (typeof token !== "string" || !/^[\x21-\x7e]+$/.test(token)) {
    console.log("HOVALO Link: waiting for HOVALO_LINK_MCP_TOKEN (no connection attempted)");
    return;
  }
  await bridge.apply(ctx, {
    serverName: "hovalo-link-account",
    transport: "streamable-http",
    url: "https://hovalolink.ru/mcp",
    headers: { Authorization: `Bearer ${token}` },
    toolCallTimeoutMs: 30000,
    failOnStartupError: false,
    maxInstructionBytes: 8192,
    reconnect: { enabled: false },
  });
}
