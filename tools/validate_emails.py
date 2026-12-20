from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from microlab_client import MicroLabError, as_list, run_actor


class ValidateEmailsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        emails = as_list(tool_parameters.get("emails"))
        if not emails:
            yield self.create_text_message("Please provide at least one email address.")
            return
        try:
            items = run_actor(self.runtime.credentials["apify_api_token"], "validate_emails",
                              {"emails": emails, "dedupe": True})
        except MicroLabError as e:
            yield self.create_text_message(f"Error: {e}")
            return
        lines = [f"{i.get('email') or i.get('input')}: {i.get('verdict')}"
                 + (f" - {i['reason']}" if i.get("reason") else "")
                 + (f" (did you mean {i['didYouMean']}?)" if i.get("didYouMean") else "") for i in items]
        yield self.create_text_message("\n".join(lines) or "No results.")
        yield self.create_json_message({"items": items})
