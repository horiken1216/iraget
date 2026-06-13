# Iraget

Iraget searches [Irasutoya](https://www.irasutoya.com/) by keyword and returns
random illustration image URLs. It can be used directly as a small CLI, or
through the included stdio MCP server.

This project is not affiliated with Irasutoya. Review and follow the
[Irasutoya terms of use](https://www.irasutoya.com/p/terms.html) before
publishing or redistributing images.

## Features

- Search Irasutoya with Japanese keywords.
- Return one or more random image candidates.
- Print plain image URLs for quick shell use.
- Print JSON with image URL, title, page URL, and credit metadata.
- Expose the same search behavior as an MCP tool named `iraget_search`.

## Requirements

- Python 3.10 or newer
- `requests`
- `beautifulsoup4`

Install the Python dependencies:

```bash
pip install requests beautifulsoup4
```

## CLI Usage

Run the CLI from the project root:

```bash
python3 iraget.py 猫
```

By default, Iraget prints a single image URL:

```text
https://blogger.googleusercontent.com/.../cat.png
```

Use `--json` when you need metadata:

```bash
python3 iraget.py 猫 --json
```

Example JSON shape:

```json
{
  "query": "猫",
  "results": [
    {
      "image_url": "https://blogger.googleusercontent.com/.../cat.png",
      "title": "猫のイラスト",
      "page_url": "https://www.irasutoya.com/..."
    }
  ],
  "credit": {
    "name": "いらすとや",
    "author": "みふねたかし",
    "url": "https://www.irasutoya.com"
  }
}
```

Request multiple candidates with `--count`:

```bash
python3 iraget.py 猫 --json --count 3
```

Multi-word queries are joined with spaces:

```bash
python3 iraget.py 仕事 会議 --json
```

## Exit Codes

| Code | Meaning |
| ---: | --- |
| 0 | Search succeeded. |
| 1 | No matching illustration was found. |
| 2 | A network request failed. |
| 3 | CLI arguments were invalid, or a required dependency is missing. |

## MCP Server

The repository includes a minimal stdio MCP server at
`mcp/iraget_server.py`. The checked-in `.mcp.json` config starts it with:

```json
{
  "mcpServers": {
    "iraget": {
      "type": "stdio",
      "command": "python3",
      "args": ["mcp/iraget_server.py"]
    }
  }
}
```

The server exposes one tool:

| Tool | Description |
| --- | --- |
| `iraget_search` | Search Irasutoya and return random image candidates with credit metadata. |

Tool input:

```json
{
  "query": "猫",
  "count": 1
}
```

`count` defaults to `1`. Request more than one result only when multiple image
candidates are actually needed.

## Claude Skill

The `.claude/skills/iraget` directory contains a local Claude skill definition
that points agents at the CLI and MCP option. It is intended for local agent
workflows and is not required to use the CLI directly.

## Attribution and Terms

The JSON output includes credit metadata:

```json
{
  "name": "いらすとや",
  "author": "みふねたかし",
  "url": "https://www.irasutoya.com"
}
```

Irasutoya's terms state that credit is optional, but if included it should be
written as `いらすとや`. Copyright belongs to Takashi Mifune. Always check the
current official terms for limits and conditions that apply to your use case.

## Development Checks

Basic local checks:

```bash
python3 -m py_compile iraget.py mcp/iraget_server.py
python3 iraget.py 猫 --json --count 1
```
