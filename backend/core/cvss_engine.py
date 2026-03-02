from typing import Dict, Tuple


def _severity_from_score(score: float) -> str:
    """Return CVSS severity label from score."""
    try:
        if score >= 9.0:
            return "Critical"
        if score >= 7.0:
            return "High"
        if score >= 4.0:
            return "Medium"
        return "Low"
    except Exception:
        return "Low"


def _bounty_range(score: float, platform: str = "generic") -> str:
    """Estimate bounty range based on score and platform norms."""
    try:
        if score >= 9.0:
            return "$3,000 - $15,000"
        if score >= 7.0:
            return "$1,000 - $7,000"
        if score >= 4.0:
            return "$300 - $2,000"
        return "$100 - $500"
    except Exception:
        return "$100 - $500"


def _map_metrics(vuln_type: str, impact_info: Dict[str, object]) -> Tuple[float, str]:
    """Map vulnerability type to CVSS score and vector."""
    try:
        mapping = {
            "RCE": (9.8, "AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"),
            "SQL Injection": (8.8, "AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H"),
            "XSS Stored": (6.1, "AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N"),
            "XSS Reflected": (6.1, "AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N"),
            "XSS DOM": (6.1, "AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N"),
            "SSRF": (7.5, "AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N"),
            "IDOR": (6.5, "AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N"),
            "CSRF": (4.3, "AV:N/AC:L/PR:N/UI:R/S:U/C:L/I:L/A:N"),
            "XXE": (7.5, "AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N"),
            "Open Redirect": (3.1, "AV:N/AC:L/PR:N/UI:R/S:U/C:N/I:L/A:N"),
            "Auth Bypass": (9.1, "AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:N"),
            "Path Traversal": (6.5, "AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N"),
            "RCE via File Upload": (9.8, "AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"),
        }

        if vuln_type == "Business Logic":
            base_score = float(impact_info.get("score", 6.0))
            score = min(7.0, max(5.0, base_score))
            return score, "AV:N/AC:L/PR:L/UI:R/S:U/C:L/I:L/A:N"

        return mapping.get(vuln_type, (5.3, "AV:N/AC:L/PR:L/UI:R/S:U/C:L/I:L/A:N"))
    except Exception:
        return 5.3, "AV:N/AC:L/PR:L/UI:R/S:U/C:L/I:L/A:N"


def calculate_cvss(vuln_type: str, description: str, impact_info: Dict[str, object]) -> Dict[str, object]:
    """Calculate CVSS score, vector, severity, and bounty estimate."""
    try:
        score, vector = _map_metrics(vuln_type, impact_info)
        severity = _severity_from_score(score)
        bounty = _bounty_range(score)
        metrics = {
            "attack_vector": vector.split("/")[0],
            "attack_complexity": vector.split("/")[1],
            "privileges_required": vector.split("/")[2],
            "user_interaction": vector.split("/")[3],
            "scope": vector.split("/")[4],
            "confidentiality": vector.split("/")[5],
            "integrity": vector.split("/")[6],
            "availability": vector.split("/")[7],
        }
        return {
            "score": round(score, 1),
            "vector": vector,
            "severity": severity,
            "metrics": metrics,
            "estimated_bounty": bounty,
        }
    except Exception as exc:
        return {
            "score": 5.0,
            "vector": "AV:N/AC:L/PR:L/UI:R/S:U/C:L/I:L/A:N",
            "severity": "Medium",
            "metrics": {"error": str(exc)},
            "estimated_bounty": "$300 - $2,000",
        }
