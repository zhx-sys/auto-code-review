import asyncio
import json
import os
from typing import List

from app.scanner.base import BaseScanner, Issue, Severity, Dimension


SEVERITY_MAP = {
    2: Severity.CRITICAL,
    1: Severity.WARNING,
    0: Severity.INFO,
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


class JSScanner(BaseScanner):
    language = "javascript"

    ESLINT_RULES_STYLE = {
        "indent", "quotes", "semi", "comma-dangle", "no-trailing-spaces",
        "eol-last", "no-multiple-empty-lines", "no-mixed-spaces-and-tabs",
        "max-len", "camelcase", "new-cap", "no-underscore-dangle",
        "spaced-comment", "multiline-comment-style",
    }

    ESLINT_RULES_QUALITY = {
        "no-unused-vars", "no-undef", "no-const-assign", "no-dupe-keys",
        "no-unreachable", "no-unsafe-negation", "no-extra-boolean-cast",
        "no-redeclare", "no-inner-declarations", "no-prototype-builtins",
        "no-case-declarations", "valid-typeof", "no-ex-assign", "no-func-assign",
        "no-import-assign", "no-setter-return",
    }

    async def _run_eslint(self, code_path: str) -> List[dict]:
        config = {
            "env": {"es2021": True, "node": True, "browser": True},
            "parserOptions": {"ecmaVersion": "latest"},
            "rules": {
                "indent": "warn",
                "quotes": ["warn", "double"],
                "semi": "warn",
                "no-unused-vars": "warn",
                "no-undef": "error",
                "no-console": "warn",
                "camelcase": "warn",
                "max-len": ["warn", {"code": 120}],
                "complexity": ["warn", 10],
            },
        }
        config_path = code_path + ".eslintrc.json"
        with open(config_path, "w") as f:
            json.dump(config, f)

        try:
            output = await _run([
                "npx", "eslint", "--format=json", "--no-eslintrc",
                "--config", config_path, code_path,
            ], timeout=90)
            data = json.loads(output) if output.strip() else []
        except (json.JSONDecodeError, Exception):
            data = []
        finally:
            if os.path.exists(config_path):
                os.remove(config_path)

        return data

    async def _to_issues(self, results: List[dict], dimension: Dimension, code_path: str) -> List[Issue]:
        issues = []
        for file_result in results:
            for msg in file_result.get("messages", []):
                sev = SEVERITY_MAP.get(msg.get("severity", 1), Severity.WARNING)
                rule_id = msg.get("ruleId", "unknown")
                issues.append(Issue(
                    file_path=file_result.get("filePath", code_path),
                    line_number=msg.get("line", 0),
                    column=msg.get("column", 0),
                    severity=sev,
                    dimension=dimension,
                    rule_id=rule_id,
                    message=msg.get("message", ""),
                ))
        return issues

    async def _filter_issues(self, results: List[dict], rule_set: set, dimension: Dimension, code_path: str) -> List[Issue]:
        filtered = []
        for file_result in results:
            msgs = [m for m in file_result.get("messages", []) if m.get("ruleId") in rule_set]
            if msgs:
                filtered.append({**file_result, "messages": msgs})
        return await self._to_issues(filtered, dimension, code_path)

    async def scan_style(self, code_path: str) -> List[Issue]:
        data = await self._run_eslint(code_path)
        return await self._filter_issues(data, self.ESLINT_RULES_STYLE, Dimension.STYLE, code_path)

    async def scan_quality(self, code_path: str) -> List[Issue]:
        data = await self._run_eslint(code_path)
        return await self._filter_issues(data, self.ESLINT_RULES_QUALITY, Dimension.QUALITY, code_path)

    async def scan_security(self, code_path: str) -> List[Issue]:
        output = await _run([
            "semgrep", "--config=auto", "--json", "--no-git-ignore",
            "--include=*.js,*.ts,*.jsx,*.tsx", code_path,
        ], timeout=120)

        issues = []
        try:
            data = json.loads(output)
        except json.JSONDecodeError:
            return issues

        for result in data.get("results", []):
            sev = Severity.WARNING
            if result.get("extra", {}).get("severity") in ("ERROR",):
                sev = Severity.CRITICAL
            start = result.get("start", {})
            issues.append(Issue(
                file_path=result.get("path", code_path),
                line_number=start.get("line", 0),
                column=start.get("col", 0),
                severity=sev,
                dimension=Dimension.SECURITY,
                rule_id=result.get("check_id", ""),
                message=result.get("extra", {}).get("message", ""),
                suggestion=result.get("extra", {}).get("fix", ""),
            ))
        return issues

    async def scan_maintainability(self, code_path: str) -> List[Issue]:
        data = await self._run_eslint(code_path)
        return await self._filter_issues(data, {"complexity", "max-len", "max-lines", "max-depth"}, Dimension.MAINTAINABILITY, code_path)
