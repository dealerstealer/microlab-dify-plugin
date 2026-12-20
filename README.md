# Micro-API Lab Tools for Dify

Three practical tools for Dify agents, chatflows and workflows:

| Tool | What it does | Price (paid to Apify, per success) |
|---|---|---|
| **Web page to Markdown** | Fetches pages and returns clean Markdown (menus, ads, cookie banners removed), title, language, date; optional RAG chunks | ~$0.0003 / page |
| **PDF to text** | Downloads PDFs by URL, returns text, page count, metadata; page ranges; arXiv/DOI links resolved | ~$0.002 / PDF |
| **Validate emails** | Syntax, MX records, disposable / role / free-provider flags, typo fix (`gmial.com` -> `gmail.com`), verdict valid / risky / invalid | ~$0.0002 / email |

Failed pages, unreadable PDFs and bad inputs are not charged.

## Setup
1. Create a free account at [apify.com](https://apify.com) (includes monthly free credit).
2. Copy your API token: Apify Console > Settings > API & Integrations.
3. In Dify: Plugins > Micro-API Lab Tools > Authorize, paste the token.

## Use cases
- **Agent that reads links:** add *Web page to Markdown* and *PDF to text* to an Agent app so it can read any URL a user pastes.
- **Knowledge base from websites:** workflow `Start (urls) -> Web page to Markdown (chunk_size 2000) -> Knowledge Retrieval / Iteration`.
- **Lead hygiene before CRM:** workflow `Start (emails) -> Validate emails -> IF verdict == valid -> HTTP to your CRM`.

Each tool returns a readable text message and a JSON message with every field (`items`).

## Limits
- Up to 25 URLs / PDFs / emails per call.
- Web pages that need JavaScript to render return an error (not charged).
- Scanned image-only PDFs have no text layer (not charged).

## Source and support
- Source: https://github.com/dealerstealer/microlab-dify-plugin
- Underlying Apify Actors: `dealerstealer/html-to-markdown`, `dealerstealer/pdf-to-text-extractor`, `dealerstealer/email-validator-mx-check`
- Contact: dealerstealer.teter@gmail.com
