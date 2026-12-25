import json 
from pathlib import Path
# Weights add up to 100
WEIGHTS = {
    "govern": 20, 
    "map": 20, 
    "measure": 30, 
    "manage": 30
}
def load_system(path:str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
def audit_system(system:dict) -> dict:
    # Scores the AI system acorss NIST AI RMF functions and then assigns a risk tier. 
    controls = system.get("controls", {})
    function_scores = {}
    failed_checks = []
    for func, weight, in WEIGHTS.items():
        checks = controls.get(func, {})
        if not checks:
            function_scores[func] = 0.0
            continue 
        passed = sum(1 for val in checks.values() if val is True)
        ratio = passed / len(checks)
        function_scores [func] = round(ratio*weight, 1)
        for name, val in checks.items():
            if not val:
                failed_checks.append(f"{func.upper()}: {name}")
    total_score = round(sum(function_scores.values()),1)
    # Hard guardrail: high-stakes system without human override = automatic fail
    high_stakes = system.get("risk_tier_context") == "HIGH"
    has_override = controls.get("manage", {}).get("human_override_enabled", False)
    if high_stakes and not has_override:
        risk_level = "CRITICAL ( NO HUMAN OVERRIDE)"
    elif total_score >= 80:
        risk_level = "LOW"
    elif total_score >= 60:
        risk_level = "MEDIUM"
    else:
        risk_level = "HIGH"
    return {
        "system_name" : system["system_name"],
        "total_score": total_score,
        "risk_level": risk_level,
        "function_scores": function_scores,
        "failed_controls": failed_checks, 
    }
def render_markdown(result: dict) -> str:
    """Format the scoring results as a clean Markdown audit report."""
    lines = [
        f"# NIST AI RMF 1.0 Audit Report: {result['system_name']}",
        f"**Score:** {result['total_score']}/100 | **Risk Level:** {result['risk_level']}",
        "",
        "## Score by Function",
    ]
    for func, score in result["function_scores"].items():
        lines.append(f"- **{func.upper()}:** {score}/{WEIGHTS[func]}")

    lines.append("")
    lines.append("## Failed Controls (Action Required)")
    if result["failed_controls"]:
        for item in result["failed_controls"]:
            lines.append(f"- [ ] `{item}`")
    else:
        lines.append("- None! All checked controls passed.")

    return "\n".join(lines)

if __name__ == "__main__":
    data = load_system("system.json")
    report_data = audit_system(data)
    markdown_report = render_markdown(report_data)

    print(markdown_report)
    Path("audit_report.md").write_text(markdown_report, encoding="utf-8")
    print("\nSaved to audit_report.md")