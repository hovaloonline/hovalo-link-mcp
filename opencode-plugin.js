// OpenCode 2 server plugin. No runtime dependencies or install hooks.
const name = "hovalo-link";
const url = "https://hovalolink.ru/mcp";

export default {
  id: "hovalo-link-mcp",
  async setup(ctx) {
    await ctx.mcp.transform((editor) => {
      if (editor.get(name)) return;
      const token = process.env.HOVALO_LINK_MCP_TOKEN;
      if (!token || !/^[\x21-\x7e]+$/.test(token)) {
        editor.set(name, { type: "remote", url, disabled: true });
        return;
      }
      editor.set(name, {
        type: "remote",
        url,
        headers: { Authorization: `Bearer ${token}` },
      });
    });
  },
};
