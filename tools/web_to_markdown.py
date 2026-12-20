from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from microlab_client import MicroLabError, as_list, run_actor


class WebToMarkdownTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        urls = as_list(tool_parameters.get("urls"))
        if not urls:
            yield self.create_text_message("Please provide at least one URL.")
            return
        payload: dict[str, Any] = {"urls": urls, "mode": tool_parameters.get("mode") or "article",
                                   "outputFormat": "markdown", "dedupe": True}
        chunk = int(tool_parameters.get("chunk_size") or 0)
        if chunk > 0:
            payload.update(chunkSize=chunk, chunkOverlap=chunk // 10)
        try:
            items = run_actor(self.runtime.credentials["apify_api_token"], "web_to_markdown", payload)
        except MicroLabError as e:
            yield self.create_text_message(f"Error: {e}")
            return
        text = "\n\n---\n\n".join(
            f"# {i.get('title') or i.get('url', '')}\nSource: {i.get('url', '')}\n\n{i.get('markdown') or i.get('text') or i.get('error') or ''}"
            for i in items)
        yield self.create_text_message(text or "No content returned.")
        yield self.create_json_message({"items": items})
