"""Generate weekly links from the dates of topic articles."""

import argparse
import re
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
START = "<!-- weekly-links:start -->"
END = "<!-- weekly-links:end -->"


def metadata(source, path):
    match = re.match(r"\A---\s*\n(.*?)\n---\s*\n", source, re.S)
    if not match:
        raise ValueError(f"{path.relative_to(ROOT)}: front matter が必要です")
    return dict(re.findall(r"^([a-z_]+):\s*(\S.*?)\s*$", match.group(1), re.M))


def parsed_date(meta, key, path):
    if key not in meta:
        raise ValueError(f"{path.relative_to(ROOT)}: {key} が必要です")
    return date.fromisoformat(meta[key])


def topic_articles():
    articles = []
    for path in sorted(DOCS.rglob("*.md")):
        if path.name in {"index.md", "calendar.md"} or "weekly" in path.relative_to(DOCS).parts:
            continue
        source = path.read_text(encoding="utf-8")
        meta = metadata(source, path)
        if meta.get("weekly", "true").lower() == "false":
            continue
        article_date = parsed_date(meta, "date", path)
        title = re.search(r"^# (.+)$", source, re.M)
        if not title:
            raise ValueError(f"{path.relative_to(ROOT)}: H1 見出しが必要です")
        articles.append((article_date, title.group(1), path))
    return articles


def render_links(week_path, start, end, articles):
    groups = defaultdict(list)
    for article_date, title, path in articles:
        if start <= article_date <= end:
            labels = {"aws": "AWS", "java": "Java", "mcp": "MCP", "jni": "JNI"}
            folder = " / ".join(labels.get(part, part.title()) for part in path.relative_to(DOCS).parts[:-1])
            target = Path("..") / path.relative_to(DOCS)
            groups[folder].append((title, target.as_posix()))
    if not groups:
        return "この週に紐付く記事はまだありません。"
    lines = []
    for folder in sorted(groups):
        lines.extend([f"### {folder}", ""])
        for title, target in groups[folder]:
            safe_title = title.replace("[", "\\[").replace("]", "\\]")
            lines.append(f"- [{safe_title}]({target})")
        lines.append("")
    return "\n".join(lines).rstrip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    articles = topic_articles()
    all_current = True
    for path in sorted((DOCS / "weekly").glob("*.md")):
        if path.name == "index.md":
            continue
        source = path.read_text(encoding="utf-8")
        meta = metadata(source, path)
        start = parsed_date(meta, "week_start", path)
        end = parsed_date(meta, "week_end", path)
        if start.weekday() != 0 or end != start + timedelta(days=6):
            raise ValueError(f"{path.relative_to(ROOT)}: 週は月曜〜日曜にしてください")
        if source.count(START) != 1 or source.count(END) != 1:
            raise ValueError(f"{path.relative_to(ROOT)}: リンク生成マーカーが必要です")
        before, rest = source.split(START, 1)
        _, after = rest.split(END, 1)
        expected = before + START + "\n" + render_links(path, start, end, articles) + "\n" + END + after
        if expected != source:
            if args.check:
                print(f"更新が必要: {path.relative_to(ROOT)}", file=sys.stderr)
                all_current = False
            else:
                path.write_text(expected, encoding="utf-8")
                print(f"更新: {path.relative_to(ROOT)}")
    return 0 if all_current else 1


if __name__ == "__main__":
    raise SystemExit(main())
