#!/usr/bin/env python3
"""把项目结论卡生成只展示结果的单文件 HTML 简报。"""

from __future__ import annotations

import argparse
import html
import re
from datetime import date
from pathlib import Path


DEFAULT_INPUT = "10_管理层结论简报.md"
DEFAULT_OUTPUT = "管理层结论简报.html"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="生成管理层 HTML 结论简报")
    parser.add_argument("project_dir", type=Path, help="IP 项目文件夹")
    parser.add_argument(
        "--input",
        default=DEFAULT_INPUT,
        help=f"结论卡文件名，默认 {DEFAULT_INPUT}",
    )
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT,
        help=f"输出 HTML 文件名，默认 {DEFAULT_OUTPUT}",
    )
    return parser.parse_args()


def split_sections(markdown: str) -> dict[str, list[str]]:
    """按二级标题拆分内容，标题前的字段放入“基本信息”。"""
    sections: dict[str, list[str]] = {"基本信息": []}
    current = "基本信息"
    for line in markdown.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            sections[current] = []
            continue
        if not line.startswith("# "):
            sections[current].append(line)
    return sections


def parse_metadata(lines: list[str]) -> dict[str, str]:
    """读取“- 字段：内容”形式的基本信息。"""
    metadata: dict[str, str] = {}
    for line in lines:
        match = re.match(r"^\s*[-*]\s*([^：:]+)[：:]\s*(.*?)\s*$", line)
        if match:
            metadata[match.group(1).strip()] = match.group(2).strip()
    return metadata


def clean_inline(value: str) -> str:
    """去掉少量 Markdown 标记，避免结论简报出现编辑符号。"""
    value = value.strip()
    value = re.sub(r"\*\*(.+?)\*\*", r"\1", value)
    value = re.sub(r"`(.+?)`", r"\1", value)
    return value


def parse_list(lines: list[str]) -> list[str]:
    """读取有序或无序列表，自动忽略空白占位项。"""
    items: list[str] = []
    for line in lines:
        match = re.match(r"^\s*(?:\d+[.、)]|[-*])\s*(.*?)\s*$", line)
        if match:
            value = clean_inline(match.group(1))
            if value:
                items.append(value)
    return items


def parse_paragraphs(lines: list[str]) -> list[str]:
    """读取普通段落，不把引用提示带进最终简报。"""
    paragraphs: list[str] = []
    buffer: list[str] = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith(">"):
            continue
        if not stripped:
            if buffer:
                paragraphs.append(clean_inline(" ".join(buffer)))
                buffer = []
            continue
        if not stripped.startswith("|"):
            buffer.append(stripped)
    if buffer:
        paragraphs.append(clean_inline(" ".join(buffer)))
    return [item for item in paragraphs if item]


def parse_table(lines: list[str]) -> list[list[str]]:
    """读取简单 Markdown 表格，返回数据行，不返回表头和分隔线。"""
    rows: list[list[str]] = []
    for line in lines:
        stripped = line.strip()
        if not (stripped.startswith("|") and stripped.endswith("|")):
            continue
        cells = [clean_inline(cell) for cell in stripped.strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", cell.replace(" ", "")) for cell in cells):
            continue
        rows.append(cells)
    if rows:
        rows = rows[1:]
    return [row for row in rows if any(row)]


def escape(value: str) -> str:
    return html.escape(value, quote=True)


def render_list(items: list[str]) -> str:
    if not items:
        return ""
    return "<ol>" + "".join(f"<li>{escape(item)}</li>" for item in items) + "</ol>"


def render_paragraphs(items: list[str]) -> str:
    if not items:
        return ""
    return "".join(f"<p>{escape(item)}</p>" for item in items)


def decision_class(decision: str) -> str:
    if decision == "继续":
        return "go"
    if decision == "暂停":
        return "stop"
    return "revise"


def build_html(metadata: dict[str, str], sections: dict[str, list[str]]) -> str:
    project_name = metadata.get("项目名称", "")
    report_date = metadata.get("汇报日期") or date.today().isoformat()
    stage = metadata.get("当前阶段") or ""
    decision = metadata.get("决策结论") or "修改后继续"
    summary = metadata.get("一句话结论") or ""
    confidence = metadata.get("结论可信度") or ""

    results = parse_list(sections.get("三个最重要结果", []))[:3]
    metrics = parse_table(sections.get("关键数字", []))[:6]
    risks = parse_list(sections.get("主要风险", []))[:3]
    advice = parse_paragraphs(sections.get("总监建议", []))
    decisions = parse_list(sections.get("待决策事项", []))[:3]
    next_steps = parse_list(sections.get("下一步", []))[:3]

    missing = []
    if not project_name:
        missing.append("项目名称")
    if not summary:
        missing.append("一句话结论")
    if not results:
        missing.append("三个最重要结果")
    if missing:
        raise ValueError("结论卡缺少内容：" + "、".join(missing))

    result_cards = "".join(
        f'<article class="result-card"><span>0{index}</span><p>{escape(item)}</p></article>'
        for index, item in enumerate(results, start=1)
    )

    if metrics:
        metric_cards = "".join(
            '<article class="metric-card">'
            f'<p class="metric-label">{escape(row[0] if len(row) > 0 else "")}</p>'
            f'<p class="metric-value">{escape(row[1] if len(row) > 1 else "")}</p>'
            f'<p class="metric-meaning">{escape(row[2] if len(row) > 2 else "")}</p>'
            "</article>"
            for row in metrics
        )
        metrics_section = f"""
    <section>
      <h3>关键数字</h3>
      <div class="metrics">{metric_cards}</div>
    </section>"""
    else:
        metrics_section = ""

    risks_panel = (
        f"""
      <article class="panel">
        <h3>主要风险</h3>
        {render_list(risks)}
      </article>"""
        if risks
        else ""
    )
    advice_panel = (
        f"""
      <article class="panel">
        <h3>总监建议</h3>
        {render_paragraphs(advice)}
      </article>"""
        if advice
        else ""
    )
    risk_advice_section = (
        f'<section class="two-col">{risks_panel}{advice_panel}</section>'
        if risks_panel or advice_panel
        else ""
    )
    decision_panel = (
        f"""
      <article class="panel decision-panel">
        <h3>待决策事项</h3>
        {render_list(decisions)}
      </article>"""
        if decisions
        else ""
    )
    next_panel = (
        f"""
      <article class="panel next-panel">
        <h3>下一步</h3>
        {render_list(next_steps)}
      </article>"""
        if next_steps
        else ""
    )
    decision_next_section = (
        f'<section class="two-col">{decision_panel}{next_panel}</section>'
        if decision_panel or next_panel
        else ""
    )
    meta_chips = "".join(
        [
            f"<span>{escape(stage)}</span>" if stage else "",
            f"<span>可信度：{escape(confidence)}</span>" if confidence else "",
        ]
    )

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex,nofollow">
  <title>{escape(project_name)}｜管理层结论简报</title>
  <style>
    :root {{
      --ink: #17202a;
      --muted: #667085;
      --paper: #f4f1ea;
      --card: #fffdf8;
      --line: #ded8cc;
      --accent: #e85d3f;
      --navy: #17324d;
      --green: #13795b;
      --amber: #a15c00;
      --red: #b42318;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      color: var(--ink);
      background:
        radial-gradient(circle at 92% 8%, rgba(232, 93, 63, .13), transparent 25rem),
        var(--paper);
      font-family: "PingFang SC", "Microsoft YaHei", system-ui, sans-serif;
      line-height: 1.65;
    }}
    main {{ width: min(1120px, calc(100% - 40px)); margin: 0 auto; padding: 56px 0 72px; }}
    .topline {{ display: flex; justify-content: space-between; gap: 24px; color: var(--muted); font-size: 14px; }}
    .eyebrow {{ color: var(--accent); font-weight: 800; letter-spacing: .16em; }}
    h1 {{ margin: 18px 0 8px; color: var(--navy); font-size: clamp(34px, 5vw, 64px); line-height: 1.08; letter-spacing: -.04em; }}
    .hero {{
      margin-top: 34px;
      padding: clamp(28px, 5vw, 54px);
      color: white;
      background: var(--navy);
      border-radius: 28px;
      box-shadow: 0 24px 60px rgba(23, 50, 77, .16);
    }}
    .hero-row {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 28px; }}
    .hero h2 {{ max-width: 820px; margin: 12px 0 0; font-size: clamp(25px, 3.6vw, 44px); line-height: 1.35; }}
    .decision {{ flex: 0 0 auto; padding: 9px 16px; border-radius: 999px; font-weight: 800; background: white; }}
    .decision.go {{ color: var(--green); }}
    .decision.revise {{ color: var(--amber); }}
    .decision.stop {{ color: var(--red); }}
    .meta {{ display: flex; flex-wrap: wrap; gap: 10px; margin-top: 30px; }}
    .meta span {{ padding: 7px 12px; color: #dce7f0; border: 1px solid #456078; border-radius: 999px; font-size: 13px; }}
    section {{ margin-top: 44px; }}
    h3 {{ margin: 0 0 20px; color: var(--navy); font-size: 28px; }}
    .results {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }}
    .result-card, .metric-card, .panel {{
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 20px;
    }}
    .result-card {{ min-height: 190px; padding: 24px; }}
    .result-card span {{ color: var(--accent); font-size: 13px; font-weight: 900; }}
    .result-card p {{ margin: 42px 0 0; font-size: 18px; font-weight: 700; line-height: 1.55; }}
    .metrics {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }}
    .metric-card {{ padding: 22px; }}
    .metric-label, .metric-meaning {{ margin: 0; color: var(--muted); font-size: 13px; }}
    .metric-value {{ margin: 7px 0; color: var(--navy); font-size: 27px; font-weight: 900; line-height: 1.25; }}
    .two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }}
    .panel {{ padding: 26px 28px; }}
    .panel h3 {{ font-size: 22px; }}
    .panel ol {{ margin: 0; padding-left: 22px; }}
    .panel li + li {{ margin-top: 13px; }}
    .decision-panel {{ background: #fff4e8; border-color: #efc99d; }}
    .next-panel {{ background: var(--navy); color: white; border-color: var(--navy); }}
    .next-panel h3 {{ color: white; }}
    @media (max-width: 760px) {{
      main {{ width: min(100% - 24px, 680px); padding-top: 28px; }}
      .topline, .hero-row {{ flex-direction: column; }}
      .results, .metrics, .two-col {{ grid-template-columns: 1fr; }}
      .result-card {{ min-height: auto; }}
      .result-card p {{ margin-top: 20px; }}
    }}
    @media print {{
      @page {{ size: A4; margin: 14mm; }}
      body {{ background: white; }}
      main {{ width: 100%; padding: 0; }}
      .hero, .result-card, .metric-card, .panel {{ break-inside: avoid; box-shadow: none; }}
      section {{ margin-top: 28px; }}
    }}
  </style>
</head>
<body>
  <main>
    <header>
      <div class="topline">
        <span class="eyebrow">结论简报</span>
        <span>{escape(report_date)}</span>
      </div>
      <h1>{escape(project_name)}</h1>
    </header>

    <section class="hero">
      <div class="hero-row">
        <h2>{escape(summary)}</h2>
        <span class="decision {decision_class(decision)}">{escape(decision)}</span>
      </div>
      <div class="meta">{meta_chips}</div>
    </section>

    <section>
      <h3>三个最重要结果</h3>
      <div class="results">{result_cards}</div>
    </section>

    {metrics_section}
    {risk_advice_section}
    {decision_next_section}
  </main>
</body>
</html>
"""


def main() -> int:
    args = parse_args()
    project_dir = args.project_dir.expanduser().resolve()
    source = project_dir / args.input
    output = project_dir / args.output

    if not project_dir.is_dir():
        raise FileNotFoundError(f"找不到项目文件夹：{project_dir}")
    if not source.is_file():
        raise FileNotFoundError(
            f"找不到结论卡：{source}\n请先填写 {DEFAULT_INPUT}。"
        )

    sections = split_sections(source.read_text(encoding="utf-8"))
    metadata = parse_metadata(sections.get("基本信息", []))
    output.write_text(build_html(metadata, sections), encoding="utf-8")
    print(f"管理层 HTML 结论简报：{output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
