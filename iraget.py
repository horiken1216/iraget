#!/usr/bin/env python3
"""
iraget.py - いらすとやからキーワードで画像をランダムに取得するCLIツール

Usage:
    python iraget.py <キーワード>
    python iraget.py <キーワード> --json
    python iraget.py <キーワード> --count 3
    python iraget.py <キーワード> --json --count 3

Requirements:
    pip install requests beautifulsoup4

Exit codes:
    0: 成功
    1: 結果なし（検索ヒットなし）
    2: ネットワークエラー
    3: 引数エラー・依存ライブラリエラー

License: MIT
いらすとや利用規約: https://www.irasutoya.com/p/terms.html
  - クレジット表記は任意。入れる場合は「いらすとや」と表記すること。
  - 著作権はみふねたかし氏が所有。
"""

import argparse
import json
import random
import sys
from urllib.parse import quote, urlparse

SEARCH_URL = "https://www.irasutoya.com/search?q={}"
HEADERS = {"User-Agent": "Mozilla/5.0"}
IMAGE_EXTENSIONS = {".gif", ".jpg", ".jpeg", ".png", ".webp"}

CREDIT = {
    "name": "いらすとや",
    "author": "みふねたかし",
    "url": "https://www.irasutoya.com",
}


class CliArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        self.print_usage(sys.stderr)
        self.exit(3, f"{self.prog}: error: {message}\n")


class DependencyError(Exception):
    """Required runtime dependency is not installed."""


class NetworkError(Exception):
    """Network request failed."""


def load_dependencies():
    try:
        import requests
        from bs4 import BeautifulSoup
    except ImportError as e:
        raise DependencyError(
            "依存ライブラリが見つかりません。pip install requests beautifulsoup4 を実行してください"
        ) from e
    return requests, BeautifulSoup


def is_image_url(url: str) -> bool:
    path = urlparse(url).path.lower()
    return any(path.endswith(ext) for ext in IMAGE_EXTENSIONS)


def fetch_entries(query: str) -> list[str]:
    """検索ページからエントリURLの一覧を返す"""
    requests, BeautifulSoup = load_dependencies()
    url = SEARCH_URL.format(quote(query))
    try:
        res = requests.get(url, headers=HEADERS, timeout=10)
        res.raise_for_status()
    except requests.RequestException as e:
        raise NetworkError(str(e)) from e
    soup = BeautifulSoup(res.text, "html.parser")
    return [a["href"] for a in soup.select(".boxim > a")]


def fetch_images(entry_url: str) -> list[dict]:
    """エントリページから画像URL・タイトルを返す"""
    requests, BeautifulSoup = load_dependencies()
    try:
        res = requests.get(entry_url, headers=HEADERS, timeout=10)
        res.raise_for_status()
    except requests.RequestException as e:
        raise NetworkError(str(e)) from e
    soup = BeautifulSoup(res.text, "html.parser")

    raw_title = soup.title.get_text(strip=True) if soup.title else ""
    title_text = raw_title.split("|")[0].strip()

    image_urls = [
        a["href"]
        for a in soup.select(".entry .separator a[href]")
        if is_image_url(a["href"])
    ]
    return [
        {"image_url": img, "title": title_text, "page_url": entry_url}
        for img in image_urls
    ]


def search(query: str, count: int = 1) -> list[dict]:
    """キーワードでいらすとやを検索し、ランダムにcount件の画像情報を返す"""
    entry_urls = fetch_entries(query)
    if not entry_urls:
        return []

    results = []
    saw_entry_success = False
    last_error = None
    random.shuffle(entry_urls)
    for entry_url in entry_urls:
        try:
            images = fetch_images(entry_url)
        except NetworkError as e:
            last_error = e
            continue
        saw_entry_success = True
        random.shuffle(images)
        results.extend(images)
        if len(results) >= count:
            break

    if not saw_entry_success and last_error is not None:
        raise last_error

    return results[:count]


def main():
    parser = CliArgumentParser(
        description="いらすとやからキーワードで画像URLを取得する"
    )
    parser.add_argument("query", nargs="+", help="検索キーワード")
    parser.add_argument("--json", action="store_true", dest="json_mode", help="JSON形式で出力")
    parser.add_argument("--count", type=int, default=1, metavar="N", help="取得件数 (デフォルト: 1)")
    args = parser.parse_args()

    if args.count < 1:
        parser.error("--count は1以上を指定してください")

    query = " ".join(args.query)

    try:
        results = search(query, args.count)
    except DependencyError as e:
        if args.json_mode:
            print(json.dumps({"error": str(e), "error_type": "dependency"}, ensure_ascii=False))
        else:
            print(f"Dependency error: {e}", file=sys.stderr)
        sys.exit(3)
    except NetworkError as e:
        if args.json_mode:
            print(json.dumps({"error": str(e), "error_type": "network"}, ensure_ascii=False))
        else:
            print(f"Network error: {e}", file=sys.stderr)
        sys.exit(2)

    if not results:
        if args.json_mode:
            print(json.dumps(
                {"error": f"「{query}」に一致するイラストが見つかりませんでした", "error_type": "not_found"},
                ensure_ascii=False
            ))
        else:
            print(f"Error: 「{query}」に一致するイラストが見つかりませんでした", file=sys.stderr)
        sys.exit(1)

    if args.json_mode:
        output = {
            "query": query,
            "results": results,
            "credit": CREDIT,
        }
        print(json.dumps(output, ensure_ascii=False, indent=2))
    else:
        for r in results:
            print(r["image_url"])


if __name__ == "__main__":
    main()
