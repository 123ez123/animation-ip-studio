#!/usr/bin/env python3
"""安装动画商业 IP 总控技能和十个自定义 Agent。

默认遇到同名目标就停止，防止误覆盖。明确传入 --replace 时，
脚本会先把旧内容移动到带时间戳的备份，再安装新版本。
"""

from __future__ import annotations

import argparse
import shutil
from datetime import datetime
from pathlib import Path

try:
    # Python 3.11 及以上版本内置 tomllib。
    import tomllib
except ModuleNotFoundError:
    # 当前 Codex 工作区也兼容 Python 3.10，因此保留 tomli 后备。
    import tomli as tomllib


SKILL_NAME = "animation-ip-studio"
EXPECTED_AGENT_COUNT = 10
# 旧版把商业化和红队合在一个 Agent 中。升级时保留备份并移出运行目录，
# 防止用户误调用已经废弃的旧角色。
LEGACY_AGENT_FILES = ("commercial-red-team-reviewer.toml",)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="安装动画商业 IP 多 Agent 团队")
    parser.add_argument(
        "--codex-dir",
        type=Path,
        default=Path.home() / ".codex",
        help="Codex 配置目录，默认 ~/.codex",
    )
    parser.add_argument(
        "--replace",
        action="store_true",
        help="备份并替换同名技能和 Agent；默认不覆盖",
    )
    return parser.parse_args()


def backup_path(target: Path, timestamp: str) -> Path:
    candidate = target.with_name(f"{target.name}.backup-{timestamp}")
    suffix = 2
    while candidate.exists():
        candidate = target.with_name(f"{target.name}.backup-{timestamp}-{suffix}")
        suffix += 1
    return candidate


def validate_agent_files(agent_files: list[Path]) -> None:
    """安装前先确认每个 TOML 至少包含三个必填字段。"""
    required = {"name", "description", "developer_instructions"}
    names: set[str] = set()
    for path in agent_files:
        with path.open("rb") as handle:
            data = tomllib.load(handle)
        missing = required.difference(data)
        if missing:
            raise ValueError(f"{path.name} 缺少字段：{sorted(missing)}")
        if data["name"] in names:
            raise ValueError(f"发现重复 Agent 名称：{data['name']}")
        names.add(data["name"])


def main() -> int:
    args = parse_args()
    source_root = Path(__file__).resolve().parent.parent
    source_agents = source_root / "custom-agents"
    agent_files = sorted(source_agents.glob("*.toml"))
    if len(agent_files) != EXPECTED_AGENT_COUNT:
        raise RuntimeError(
            f"预期 {EXPECTED_AGENT_COUNT} 个 Agent，实际找到 {len(agent_files)} 个。"
        )
    validate_agent_files(agent_files)

    codex_dir = args.codex_dir.expanduser().resolve()
    skills_dir = codex_dir / "skills"
    agents_dir = codex_dir / "agents"
    skill_target = skills_dir / SKILL_NAME
    agent_targets = [agents_dir / path.name for path in agent_files]
    legacy_targets = [agents_dir / name for name in LEGACY_AGENT_FILES]
    conflicts = [
        path
        for path in [skill_target, *agent_targets, *legacy_targets]
        if path.exists()
    ]

    if conflicts and not args.replace:
        conflict_text = "\n".join(f"  - {path}" for path in conflicts)
        raise FileExistsError(
            "发现同名目标，未执行覆盖。需要更新时使用 --replace：\n"
            f"{conflict_text}"
        )

    skills_dir.mkdir(parents=True, exist_ok=True)
    agents_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")

    for target in conflicts:
        backup = backup_path(target, timestamp)
        shutil.move(str(target), str(backup))
        print(f"已备份：{target} -> {backup}")

    shutil.copytree(
        source_root,
        skill_target,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"),
    )
    print(f"已安装技能：{skill_target}")

    for source in agent_files:
        target = agents_dir / source.name
        shutil.copy2(source, target)
        print(f"已安装 Agent：{target}")

    print("安装完成。重新打开一个 Codex 任务后即可使用最新配置。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
