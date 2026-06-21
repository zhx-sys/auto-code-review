import re
from typing import List

from app.scanner.base import BaseScanner, Issue, Severity, Dimension


HARDCODED_PATTERNS = [
    (re.compile(r"(?:password|passwd|pwd|secret|token|api_key|apikey)\s*[:=]\s*['\"][^'\"]+['\"]", re.I),
     "可能存在硬编码的凭据/密钥", Severity.CRITICAL),
    (re.compile(r"(?:SELECT|INSERT|UPDATE|DELETE)\s+.+\s+FROM\s+.+['\"]\s*\+", re.I),
     "可能存在 SQL 注入风险（字符串拼接 SQL）", Severity.CRITICAL),
    (re.compile(r"eval\s*\(", re.I),
     "使用了 eval()，存在代码注入风险", Severity.WARNING),
    (re.compile(r"exec\s*\(", re.I),
     "使用了 exec()，存在代码注入风险", Severity.WARNING),
    (re.compile(r"os\.system\s*\(", re.I),
     "使用了 os.system()，存在命令注入风险", Severity.WARNING),
    (re.compile(r"subprocess\.(?:call|Popen)\s*\(.+shell\s*=\s*True", re.I),
     "subprocess 启用了 shell=True，存在命令注入风险", Severity.WARNING),
]


class GenericScanner(BaseScanner):
    language = "text"

    async def scan_style(self, code_path: str) -> List[Issue]:
        issues = []
        with open(code_path, "r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()

        for i, line in enumerate(lines, 1):
            if line.rstrip("\n").rstrip("\r").endswith(" ") or line.rstrip("\n").rstrip("\r").endswith("\t"):
                issues.append(Issue(
                    file_path=code_path,
                    line_number=i,
                    severity=Severity.INFO,
                    dimension=Dimension.STYLE,
                    rule_id="TRAILING-WS",
                    message="行尾有多余空白字符",
                ))
            if "\t" in line:
                issues.append(Issue(
                    file_path=code_path,
                    line_number=i,
                    severity=Severity.INFO,
                    dimension=Dimension.STYLE,
                    rule_id="TAB-CHAR",
                    message="包含 Tab 字符，建议统一使用空格缩进",
                ))

        if lines and not lines[-1].endswith("\n"):
            issues.append(Issue(
                file_path=code_path,
                line_number=len(lines),
                severity=Severity.INFO,
                dimension=Dimension.STYLE,
                rule_id="MISSING-EOL",
                message="文件末尾缺少换行符",
            ))

        return issues

    async def scan_quality(self, code_path: str) -> List[Issue]:
        return []

    async def scan_security(self, code_path: str) -> List[Issue]:
        issues = []
        with open(code_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()

        for pattern, message, severity in HARDCODED_PATTERNS:
            for match in pattern.finditer(content):
                line_num = content[:match.start()].count("\n") + 1
                issues.append(Issue(
                    file_path=code_path,
                    line_number=line_num,
                    severity=severity,
                    dimension=Dimension.SECURITY,
                    rule_id="GEN-SEC",
                    message=message,
                ))

        return issues

    async def scan_maintainability(self, code_path: str) -> List[Issue]:
        issues = []
        with open(code_path, "r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()

        total_lines = len(lines)
        if total_lines > 5000:
            issues.append(Issue(
                file_path=code_path,
                line_number=0,
                severity=Severity.WARNING,
                dimension=Dimension.MAINTAINABILITY,
                rule_id="TOO-LONG",
                message=f"文件过长 ({total_lines} 行)，建议拆分",
            ))

        # 嵌套深度（简单启发式）
        max_depth = 0
        current = 0
        for i, line in enumerate(lines, 1):
            stripped = line.lstrip()
            indent = len(line) - len(stripped)
            if indent > current + 4:
                current = indent
            elif indent < current:
                max_depth = max(max_depth, current // 4)
                current = indent
        max_depth = max(max_depth, current // 4)

        if max_depth > 6:
            issues.append(Issue(
                file_path=code_path,
                line_number=0,
                severity=Severity.WARNING,
                dimension=Dimension.MAINTAINABILITY,
                rule_id="DEEP-NEST",
                message=f"最大嵌套深度约 {max_depth} 层，建议降低嵌套层级",
            ))

        return issues
