"""Langflow custom component: Micro-API Lab tools (web->Markdown, PDF->text, email check) via Apify.

Paste into Langflow: New Custom Component > Code, or put this file in your LANGFLOW_COMPONENTS_PATH.
Enable "Tool Mode" on the component to give it to an Agent.
"""
import json
import urllib.request

from langflow.custom import Component
from langflow.io import DropdownInput, MessageTextInput, Output, SecretStrInput
from langflow.schema import Data

ACTORS = {
    "Web page to Markdown": ("dealerstealer~html-to-markdown", "urls"),
    "PDF to text": ("dealerstealer~pdf-to-text-extractor", "pdfUrls"),
    "Validate emails": ("dealerstealer~email-validator-mx-check", "emails"),
}


class MicroLabTools(Component):
    display_name = "Micro-API Lab Tools"
    description = "Read web pages as Markdown, extract PDF text, validate emails (pay-per-use via your Apify token)."
    icon = "wrench"
    name = "MicroLabTools"

    inputs = [
        SecretStrInput(name="apify_token", display_name="Apify API token", required=True),
        DropdownInput(name="operation", display_name="Operation", options=list(ACTORS), value="Web page to Markdown"),
        MessageTextInput(name="items", display_name="URLs / PDF URLs / emails",
                         info="Comma or newline separated, max 25.", tool_mode=True, required=True),
    ]
    outputs = [Output(display_name="Results", name="results", method="run_tool")]

    def run_tool(self) -> list[Data]:
        actor, field = ACTORS[self.operation]
        values = [v.strip() for v in str(self.items).replace(",", "\n").split("\n") if v.strip()][:25]
        payload = {field: values, "dedupe": True}
        if field == "urls":
            payload.update(mode="article", outputFormat="markdown")
        req = urllib.request.Request(
            f"https://api.apify.com/v2/acts/{actor}/run-sync-get-dataset-items?timeout=220",
            data=json.dumps(payload).encode(), method="POST",
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {self.apify_token}"})
        with urllib.request.urlopen(req, timeout=240) as resp:
            items = json.loads(resp.read().decode() or "[]")
        self.status = f"{len(items)} results"
        return [Data(data=i, text_key="markdown" if field == "urls" else "text" if field == "pdfUrls" else "verdict")
                for i in items]
