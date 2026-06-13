---
name: iraget
description: Search Irasutoya by Japanese keywords and return random illustration image URLs. Use when the user asks for いらすとや/irasutoya images, Japanese illustration URLs, or wants an image candidate for a keyword without manually browsing the site.
---

# Iraget

Use the `iraget.py` CLI to search Irasutoya and return image URLs with attribution metadata.

## Quick Start

From this project root:

```bash
python3 iraget.py "<keyword>" --json --count 1
```

If the current working directory does not contain `iraget.py`, use:

```bash
python3 /mnt/p/projects/iraget/iraget.py "<keyword>" --json --count 1
```

Use `--count N` for multiple candidates. Prefer `--json` when the response needs title, page URL, or credit information.

## Response Guidance

- Return the selected `image_url`.
- Include `title` and `page_url` when available.
- Mention the credit object when the user will reuse the image publicly.
- If the command exits `1`, say no matching illustration was found.
- If it exits `2`, report the network error concisely.
- If it exits `3`, report the dependency or argument problem and suggest `pip install requests beautifulsoup4`.

## MCP Option

If an MCP client has this project configured, call the `iraget_search` tool instead of running the CLI directly. It accepts:

- `query`: Japanese search keyword.
- `count`: Number of random image candidates, default `1`.
