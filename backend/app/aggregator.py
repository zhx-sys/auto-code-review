from typing import List, Dict, Any
from collections import defaultdict

from app.scanner.base import Issue, Severity, Dimension, ScanResult


SEVERITY_DEDUCTION = {
    Severity.CRITICAL: 5,
    Severity.WARNING: 2,
    Severity.INFO: 1,
}

DIMENSION_MAX = 25


def aggregate(result: ScanResult) -> Dict[str, Any]:
    by_dim: Dict[Dimension, List[Issue]] = defaultdict(list)
    for issue in result.issues:
        by_dim[issue.dimension].append(issue)

    dimensions = {}
    total = 0

    for dim in Dimension:
        max_score = DIMENSION_MAX
        if dim.value in result.skipped:
            dimensions[dim.value] = {"score": 0, "issues": [], "skipped": True}
            continue

        issues = by_dim.get(dim, [])
        deduction = sum(SEVERITY_DEDUCTION.get(i.severity, 0) for i in issues)
        score = max(0, max_score - deduction)

        dimensions[dim.value] = {
            "score": score,
            "issues": [i.to_dict() for i in issues],
            "skipped": False,
        }
        total += score

    return {
        "score": min(100, total),
        "dimensions": dimensions,
        "skipped_dimensions": result.skipped,
    }
