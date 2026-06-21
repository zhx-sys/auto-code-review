import asyncio
import os
import traceback
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import STORAGE_DIR
from app.models import Task, Report
from app.scanner.registry import get_scanner
from app.scanner.base import ScanResult, Dimension
from app.aggregator import aggregate


async def run_scan(task_id: str, db_factory):
    """后台执行扫描任务。db_factory 是创建 AsyncSession 的可调用对象。"""
    async with db_factory() as db:
        task = await db.get(Task, task_id)
        if not task:
            return

        task.status = "scanning"
        await db.commit()

        scanner = get_scanner(task.language or "text")
        if not scanner:
            scanner = get_scanner("text")

        result = ScanResult(language=task.language or "text")
        code_path = task.source_code_path

        dimensions_map = {
            "style": scanner.scan_style,
            "quality": scanner.scan_quality,
            "security": scanner.scan_security,
            "maintainability": scanner.scan_maintainability,
        }

        async def scan_dim(name, fn):
            try:
                issues = await fn(code_path)
                return name, issues, None
            except Exception as e:
                return name, [], str(e)

        tasks_coro = [scan_dim(name, fn) for name, fn in dimensions_map.items()]
        results_list = await asyncio.gather(*tasks_coro)

        for dim_name, issues, error in results_list:
            if error:
                result.skipped.append(dim_name)
            else:
                for issue in issues:
                    issue.dimension = Dimension(dim_name)
                    result.issues.append(issue)

        aggregated = aggregate(result)

        # 生成 Markdown 报告
        report_path = os.path.join(STORAGE_DIR, "reports", f"{task_id}.md")
        md = _build_markdown(task.language or "text", aggregated)
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(md)

        # 更新数据库
        task.status = "completed"
        task.score = aggregated["score"]
        task.dimensions = aggregated["dimensions"]
        task.updated_at = datetime.now(timezone.utc)

        report = Report(
            task_id=task_id,
            format="markdown",
            file_path=report_path,
        )
        db.add(report)
        await db.commit()


def _build_markdown(language: str, aggregated: dict) -> str:
    lines = [
        f"# Code Review Report",
        f"",
        f"- **Language**: {language}",
        f"- **Overall Score**: {aggregated['score']} / 100",
        f"",
        "---",
        "",
    ]

    dims = aggregated.get("dimensions", {})
    dim_names = {
        "style": "代码风格",
        "quality": "代码质量",
        "security": "安全性",
        "maintainability": "可维护性",
    }

    for key, label in dim_names.items():
        d = dims.get(key, {})
        score = d.get("score", 0)
        skipped = d.get("skipped", False)
        lines.append(f"## {label}  ({score}/25)" + (" [跳过]" if skipped else ""))
        lines.append("")

        issues = d.get("issues", [])
        if not issues:
            lines.append("未发现问题。")
            lines.append("")
            continue

        severity_icons = {"critical": "🔴", "warning": "🟡", "info": "🔵"}
        for issue in issues:
            icon = severity_icons.get(issue.get("severity", "info"), "⚪")
            lines.append(f"- {icon} **[{issue.get('rule_id', '')}]** {issue.get('message', '')}")
            if issue.get("line_number"):
                lines.append(f"  - 位置: 第 {issue.get('line_number')} 行")
            if issue.get("suggestion"):
                lines.append(f"  - 建议: {issue.get('suggestion')}")
            lines.append("")

    if aggregated.get("skipped_dimensions"):
        lines.append("---")
        lines.append(f"*注意：以下维度因工具执行失败已跳过: {', '.join(aggregated['skipped_dimensions'])}*")
        lines.append("")

    return "\n".join(lines)
