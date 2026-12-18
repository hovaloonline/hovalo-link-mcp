const plugin = require("@opencode/plugin");
const ui = require("@opencode/ui");

module.exports = plugin.defineWindow((ctx) => {
  const layout = ctx.GetService("Layout");
  ctx.AddCommand({
    id: "open",
    title: "HOVALO Link: Connection help",
    slash: { name: "hovalo-link" },
    run: () => layout.TogglePanel("connection"),
  });
  ctx.AddPanel({
    id: "connection",
    title: "HOVALO Link",
    render: () => ui.text(
      "In the MCP menu, look for hovalo-link. Set HOVALO_LINK_MCP_TOKEN " +
      "in the OpenCode server environment, then restart OpenCode. " +
      "Use a read-only token for your first test. Never paste the token into chat."
    ),
  });
});
