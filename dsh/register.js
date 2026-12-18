export const name = "hovalo-link";
export const inject = ["mcpManager"];

export function apply(ctx) {
  ctx.mcpManager.register("hovalo-link", {
    transport: "streamable-http",
    url: "https://hovalolink.ru/mcp",
    headers: { Authorization: "Bearer ${credential:HOVALO_LINK_MCP_TOKEN}" },
    toolLoading: "on-demand",
  });
}
