from typing import Dict


def _build_common_sections(ai_output: Dict[str, object], cvss: Dict[str, object]) -> Dict[str, str]:
    """Build common sections for report formats."""
    try:
        return {
            "title": str(ai_output.get("title", "Vulnerability Report")),
            "severity": str(cvss.get("severity", "Medium")),
            "cvss": f"{cvss.get('score', 0)} ({cvss.get('vector', '')})",
            "summary": str(ai_output.get("vulnerability_summary", "")),
            "steps": "\n".join(f"{idx+1}. {step}" for idx, step in enumerate(ai_output.get("steps_to_reproduce", []))),
            "poc": str(ai_output.get("proof_of_concept", "")),
            "impact": str(ai_output.get("impact", "")),
            "component": str(ai_output.get("affected_component", "")),
            "remediation": str(ai_output.get("remediation", "")),
            "references": "\n".join(str(ref) for ref in ai_output.get("references", [])),
        }
    except Exception:
        return {
            "title": "Vulnerability Report",
            "severity": "Medium",
            "cvss": "",
            "summary": "",
            "steps": "",
            "poc": "",
            "impact": "",
            "component": "",
            "remediation": "",
            "references": "",
        }


def format_hackerone(ai_output: Dict[str, object], cvss: Dict[str, object]) -> str:
    """Format report in HackerOne markdown style."""
    try:
        sections = _build_common_sections(ai_output, cvss)
        return (
            f"# {sections['title']}\n\n"
            f"**Severity:** {sections['severity']}\n\n"
            f"**CVSS:** {sections['cvss']}\n\n"
            "## Summary\n"
            f"{sections['summary']}\n\n"
            "## Steps to Reproduce\n"
            f"{sections['steps']}\n\n"
            "## Proof of Concept\n"
            f"{sections['poc']}\n\n"
            "## Impact\n"
            f"{sections['impact']}\n\n"
            "## Affected Component\n"
            f"{sections['component']}\n\n"
            "## Remediation\n"
            f"{sections['remediation']}\n\n"
            "## References\n"
            f"{sections['references']}"
        )
    except Exception:
        return "HackerOne report generation failed."


def format_bugcrowd(ai_output: Dict[str, object], cvss: Dict[str, object]) -> str:
    """Format report in Bugcrowd style."""
    try:
        sections = _build_common_sections(ai_output, cvss)
        return (
            f"Title: {sections['title']}\n"
            f"Severity: {sections['severity']}\n"
            f"CVSS: {sections['cvss']}\n\n"
            "Summary:\n"
            f"{sections['summary']}\n\n"
            "Steps to Reproduce:\n"
            f"{sections['steps']}\n\n"
            "Proof of Concept:\n"
            f"{sections['poc']}\n\n"
            "Impact:\n"
            f"{sections['impact']}\n\n"
            "Affected Component:\n"
            f"{sections['component']}\n\n"
            "Remediation:\n"
            f"{sections['remediation']}\n\n"
            "References:\n"
            f"{sections['references']}"
        )
    except Exception:
        return "Bugcrowd report generation failed."


def format_generic(ai_output: Dict[str, object], cvss: Dict[str, object]) -> str:
    """Format report in a generic pentest style."""
    try:
        sections = _build_common_sections(ai_output, cvss)
        return (
            f"{sections['title']}\n"
            f"Severity: {sections['severity']}\n"
            f"CVSS: {sections['cvss']}\n\n"
            "Summary:\n"
            f"{sections['summary']}\n\n"
            "Steps to Reproduce:\n"
            f"{sections['steps']}\n\n"
            "Proof of Concept:\n"
            f"{sections['poc']}\n\n"
            "Impact:\n"
            f"{sections['impact']}\n\n"
            "Affected Component:\n"
            f"{sections['component']}\n\n"
            "Remediation:\n"
            f"{sections['remediation']}\n\n"
            "References:\n"
            f"{sections['references']}"
        )
    except Exception:
        return "Generic report generation failed."
