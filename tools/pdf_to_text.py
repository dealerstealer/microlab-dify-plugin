from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from microlab_client import MicroLabError, as_list, run_actor


class PdfToTextTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        urls = as_list(tool_parameters.get("pdf_urls"))
        if not urls:
            yield self.create_text_message("Please provide at least one PDF URL.")
            return
        payload: dict[str, Any] = {"pdfUrls": urls, "dedupe": True}
        if tool_parameters.get("page_range"):
            payload["pageRange"] = str(tool_parameters["page_range"])
        try:
            items = run_actor(self.runtime.credentials["apify_api_token"], "pdf_to_text", payload)
        except MicroLabError as e:
            yield self.create_text_message(f"Error: {e}")
            return
        text = "\n\n---\n\n".join(
            f"Source: {i.get('url', '')} ({i.get('pageCount', '?')} pages)\n\n{i.get('text') or i.get('error') or ''}"
            for i in items)
        yield self.create_text_message(text or "No text returned.")
        yield self.create_json_message({"items": items})
