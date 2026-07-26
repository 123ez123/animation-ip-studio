#!/usr/bin/env python3
"""生成中文可读合并版和可迁移 .skill 压缩包。"""

from __future__ import annotations

import argparse
import zipfile
from pathlib import Path


SKIP_PARTS = {"__pycache__", ".DS_Store"}
MERGE_ORDER = [
    "SKILL.md",
    "references/usage-examples.md",
    "references/roles-and-handoffs.md",
    "references/role-audit.md",
    "references/research-positioning.md",
    "references/character-visual-design.md",
    "references/data-commercial-review.md",
    "references/compliance-ip.md",
    "references/best-practice-sources.md",
    "references/templates-scorecards.md",
    "references/virtual-test-cases.md",
    "references/executive-brief.md",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="构建动画商业 IP 技能交付包")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent.parent,
        help="交付目录，默认是技能源码的父目录",
    )
    return parser.parse_args()


def should_skip(path: Path) -> bool:
    return any(part in SKIP_PARTS for part in path.parts) or path.suffix == ".pyc"


def build_readable_copy(source_root: Path, output: Path) -> None:
    """把核心工作流和十个角色配置合并成方便阅读的 Markdown。"""
    sections = [
        "# 动画商业 IP 开发部｜中文可读合并版\n",
        "> 本文件用于阅读和审核。Codex 实际运行入口是技能目录中的 `SKILL.md`，专业角色配置位于 `custom-agents/`。\n",
    ]
    for relative in MERGE_ORDER:
        path = source_root / relative
        sections.append(f"\n---\n\n## 来源：`{relative}`\n\n")
        sections.append(path.read_text(encoding="utf-8"))

    sections.append("\n---\n\n# 十个自定义 Agent 配置\n")
    for path in sorted((source_root / "custom-agents").glob("*.toml")):
        sections.append(f"\n## `{path.name}`\n\n```toml\n")
        sections.append(path.read_text(encoding="utf-8"))
        sections.append("\n```\n")

    output.write_text("".join(sections), encoding="utf-8")


def build_skill_bundle(source_root: Path, output: Path) -> None:
    """把完整源码以 animation-ip-studio/ 为根目录写入 zip 风格 .skill。"""
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(source_root.rglob("*")):
            if not path.is_file() or should_skip(path):
                continue
            relative = path.relative_to(source_root.parent)
            archive.write(path, relative.as_posix())


def main() -> int:
    args = parse_args()
    source_root = Path(__file__).resolve().parent.parent
    output_dir = args.output_dir.expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    readable = output_dir / "动画商业IP开发部-中文可读版.md"
    bundle = output_dir / "animation-ip-studio.skill"
    build_readable_copy(source_root, readable)
    build_skill_bundle(source_root, bundle)

    print(f"中文可读版：{readable}")
    print(f"迁移包：{bundle}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
