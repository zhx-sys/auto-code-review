import asyncio
import json
import os
import re
from typing import List

from app.scanner.base import BaseScanner, Issue, Severity, Dimension


SEVERITY_MAP = {
    "E": Severity.CRITICAL,
    "F": Severity.CRITICAL,
    "C": Severity.WARNING,
    "R": Severity.WARNING,
    "W": Severity.WARNING,
    "N": Severity.INFO,
}

PYLINT_SEVERITY = {
    "fatal": Severity.CRITICAL,
    "error": Severity.CRITICAL,
    "warning": Severity.WARNING,
    "refactor": Severity.WARNING,
    "convention": Severity.INFO,
    "info": Severity.INFO,
}

BANDIT_SEVERITY = {
    "HIGH": Severity.CRITICAL,
    "MEDIUM": Severity.WARNING,
    "LOW": Severity.INFO,
}


async def _run(cmd: list[str], timeout: int = 60) -> str:
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except asyncio.TimeoutError:
        proc.kill()
        return ""
    return stdout.decode("utf-8", errors="replace")


class PythonScanner(BaseScanner):
    language = "python"

    async def scan_style(self, code_path: str) -> List[Issue]:
        output = await _run(["flake8", "--format=default", code_path])
        issues = []
        for line in output.splitlines():
            match = re.match(r"^(.+):(\d+):(\d+):\s*(\w)(\d+)\s+(.+)$", line.strip())
            if match:
                fpath, lnum, col, code_type, code_num, msg = match.groups()
                sev = SEVERITY_MAP.get(code_type, Severity.INFO)
                issues.append(Issue(
                    file_path=fpath,
                    line_number=int(lnum),
                    column=int(col),
                    severity=sev,
                    dimension=Dimension.STYLE,
                    rule_id=f"{code_type}{code_num}",
                    message=msg,
                ))
        return issues

    async def scan_quality(self, code_path: str) -> List[Issue]:
        output = await _run(["pylint", "--output-format=json", code_path], timeout=120)
        issues = []
        try:
            data = json.loads(output) if output.strip() else []
        except json.JSONDecodeError:
            return issues

        for item in data:
            sev = PYLINT_SEVERITY.get(item.get("type", ""), Severity.INFO)
            issues.append(Issue(
                file_path=item.get("path", code_path),
                line_number=item.get("line", 0),
                column=item.get("column", 0),
                severity=sev,
                dimension=Dimension.QUALITY,
                rule_id=item.get("message-id", ""),
                message=item.get("message", ""),
            ))
        return issues

    async def scan_security(self, code_path: str) -> List[Issue]:
        output = await _run(["bandit", "-f", "json", "-q", code_path])
        issues = []
        try:
            data = json.loads(output)
        except json.JSONDecodeError:
            return issues

        for item in data.get("results", []):
            sev = BANDIT_SEVERITY.get(item.get("issue_severity", ""), Severity.INFO)
            issues.append(Issue(
                file_path=item.get("filename", code_path),
                line_number=item.get("line_number", 0),
                column=item.get("col_offset", 0),
                severity=sev,
                dimension=Dimension.SECURITY,
                rule_id=item.get("test_id", ""),
                message=item.get("issue_text", ""),
                suggestion=item.get("more_info", ""),
            ))
        return issues

    async def scan_maintainability(self, code_path: str) -> List[Issue]:
        cc_output = await _run(["radon", "cc", "-s", code_path])
        mi_output = await _run(["radon", "mi", "-s", code_path])

        issues = []

        # 圈复杂度
        for line in cc_output.splitlines():
            match = re.match(r"\s+(\w)\s+(\d+):(\d+)\s+(.+)\s+-\s+(\w)\s+\((\d+)\)", line.strip())
            if match:
                block_type, lnum, col, name, rank, score = match.groups()
                sev = Severity.INFO
                if rank in ("C",):
                    sev = Severity.WARNING
                if rank in ("D", "E", "F"):
                    sev = Severity.CRITICAL
                if int(score) > 6:
                    issues.append(Issue(
                        file_path=code_path,
                        line_number=int(lnum),
                        column=int(col),
                        severity=sev,
                        dimension=Dimension.MAINTAINABILITY,
                        rule_id=f"CC-{rank}",
                        message=f"圈复杂度过高: {name} 复杂度={score} (等级{rank})",
                        suggestion="建议拆分函数或简化逻辑分支",
                    ))

        # 可维护性指数
        match_mi = re.search(r"([\d.]+)", mi_output)
        if match_mi:
            mi = float(match_mi.group(1))
            if mi < 40:
                issues.append(Issue(
                    file_path=code_path,
                    line_number=0,
                    severity=Severity.WARNING,
                    dimension=Dimension.MAINTAINABILITY,
                    rule_id="MI-LOW",
                    message=f"可维护性指数偏低: {mi:.1f}",
                    suggestion="整体代码复杂度较高，建议重构",
                ))

        return issues
