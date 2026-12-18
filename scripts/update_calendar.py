"""Build date navigation from topic-organized Markdown articles (stdlib only)."""

import argparse
import calendar
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
START = "<!-- calendar:start -->"
END = "<!-- calendar:end -->"


def articles_by_date():
    articles = defaultdict(list)
    for path in sorted(DOCS.rglob("*.md")):
        if path.name in {"index.md", "calendar.md"} or "weekly" in path.relative_to(DOCS).parts:
            continue
        source = path.read_text(encoding="utf-8")
        front_matter = re.match(r"\A---\s*\n(.*?)\n---\s*\n", source, re.S)
        if front_matter and re.search(r"^calendar:\s*false\s*$", front_matter.group(1), re.M):
            continue
        match = re.search(r"^date:\s*(\d{4}-\d{2}-\d{2})\s*$", front_matter.group(1), re.M) if front_matter else None
        if not match:
            raise ValueError(f"{path.relative_to(ROOT)}: date: YYYY-MM-DD が必要です")
        recorded = date.fromisoformat(match.group(1))
        title = re.search(r"^# (.+)$", source, re.M)
        if not title:
            raise ValueError(f"{path.relative_to(ROOT)}: H1 見出しが必要です")
        articles[recorded].append((title.group(1), path.relative_to(DOCS).as_posix()))
    return articles


def month_table(year, month, dates, prefix):
    lines = [f"### {year}年{month}月", "", "| 日 | 月 | 火 | 水 | 木 | 金 | 土 |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for week in calendar.Calendar(firstweekday=6).monthdatescalendar(year, month):
        cells = []
        for day in week:
            if day.month != month:
                cells.append(" ")
            elif day in dates:
                count = len(dates[day])
                label = str(day.day) + (f" ({count})" if count > 1 else "")
                cells.append(f"[{label}]({prefix}#{day.isoformat()})")
            else:
                cells.append(str(day.day))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def write_or_check(path, expected, check):
    current = path.read_text(encoding="utf-8") if path.exists() else None
    if current == expected:
        return True
    if check:
        print(f"更新が必要: {path.relative_to(ROOT)}", file=sys.stderr)
        return False
    path.write_text(expected, encoding="utf-8")
    print(f"更新: {path.relative_to(ROOT)}")
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="生成ファイルが最新か確認")
    args = parser.parse_args()
    articles = articles_by_date()
    months = sorted({(day.year, day.month) for day in articles}, reverse=True)

    if months:
        year, month = months[0]
        home_calendar = month_table(year, month, articles, "calendar.md")
    else:
        home_calendar = "まだ記事はありません。"

    home = DOCS / "index.md"
    original = home.read_text(encoding="utf-8")
    if original.count(START) != 1 or original.count(END) != 1:
        raise ValueError("docs/index.md にカレンダーの開始・終了マーカーが必要です")
    head, remainder = original.split(START, 1)
    _, tail = remainder.split(END, 1)
    expected_home = head + START + "\n" + home_calendar + "\n" + END + tail

    archive = ["# 日付から探す", "", "記事は分野別フォルダで管理しています。記事の記録対象日から探せます。", ""]
    for year, month in months:
        archive.extend([month_table(year, month, articles, "calendar.md"), ""])
        for day in sorted((d for d in articles if (d.year, d.month) == (year, month)), reverse=True):
            archive.extend([f"## {day.isoformat()}", ""])
            for title, path in articles[day]:
                safe_title = title.replace("[", "\\[").replace("]", "\\]")
                archive.append(f"- [{safe_title}]({path})")
            archive.append("")
    if not months:
        archive.extend(["まだ記事はありません。", ""])

    good_home = write_or_check(home, expected_home, args.check)
    good_archive = write_or_check(DOCS / "calendar.md", "\n".join(archive), args.check)
    return 0 if good_home and good_archive else 1


if __name__ == "__main__":
    raise SystemExit(main())
