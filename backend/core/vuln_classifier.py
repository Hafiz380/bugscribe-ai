import re
from typing import Dict, List, Optional, Tuple


def _extract_http_details(text: str) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    """Extract HTTP method, endpoint, and affected parameter from raw input."""
    try:
        http_method = None
        endpoint = None
        affected_parameter = None
        first_line = text.strip().splitlines()[0] if text.strip() else ""
        match = re.match(r"^(GET|POST|PUT|PATCH|DELETE|OPTIONS|HEAD)\s+(\S+)", first_line)
        if match:
            http_method = match.group(1)
            endpoint = match.group(2)
        query_match = re.search(r"[?&]([a-zA-Z0-9_\-]+)=", text)
        if query_match:
            affected_parameter = query_match.group(1)
        body_match = re.search(r"\b([a-zA-Z0-9_\-]+)=([^&\s]+)", text)
        if not affected_parameter and body_match:
            affected_parameter = body_match.group(1)
        return http_method, endpoint, affected_parameter
    except Exception:
        return None, None, None


def _match_indicators(text: str, keywords: List[str]) -> List[str]:
    """Return indicators found in text based on keyword list."""
    try:
        indicators = []
        lower_text = text.lower()
        for keyword in keywords:
            if keyword.lower() in lower_text:
                indicators.append(keyword)
        return indicators
    except Exception:
        return []


def classify_vulnerability(text: str) -> Dict[str, object]:
    """Classify vulnerability type and extract key request details."""
    try:
        patterns = {
            "SQL Injection": ["union select", "sql", "sqlite", "mysql", "postgres", "information_schema"],
            "XSS Stored": ["stored xss", "persist", "saved", "<script", "onerror=", "onload="],
            "XSS Reflected": ["reflected xss", "<script", "alert(", "prompt(", "confirm("],
            "XSS DOM": ["dom xss", "document.location", "innerhtml", "document.write"],
            "SSRF": ["ssrf", "internal", "metadata", "169.254.169.254", "http://localhost", "file://"],
            "IDOR": ["idor", "insecure direct object", "object id", "user_id", "account id"],
            "RCE": ["rce", "remote code", "command execution", "cmd=", "bash", "powershell", "`", "system("],
            "CSRF": ["csrf", "cross-site request forgery", "state change", "no csrf token"],
            "XXE": ["xxe", "<!doctype", "<!entity", "xml external entity"],
            "Open Redirect": ["open redirect", "redirect=", "next=", "return="],
            "Auth Bypass": ["auth bypass", "authentication bypass", "skip login", "bypass"],
            "Path Traversal": ["../", "..\\", "path traversal", "directory traversal"],
            "LFI": ["lfi", "local file inclusion", "/etc/passwd", "boot.ini"],
            "RFI": ["rfi", "remote file inclusion", "http://", "https://"],
            "Business Logic": ["business logic", "workflow", "race condition", "logic flaw"],
            "Information Disclosure": ["information disclosure", "leak", "debug", "stack trace", "sensitive data"],
            "Broken Access Control": ["access control", "unauthorized", "forbidden", "permission", "privilege"],
        }

        all_matches: Dict[str, List[str]] = {}
        for vuln_type, keywords in patterns.items():
            indicators = _match_indicators(text, keywords)
            if indicators:
                all_matches[vuln_type] = indicators

        http_method, endpoint, affected_parameter = _extract_http_details(text)

        if all_matches:
            top_type = max(all_matches.items(), key=lambda item: len(item[1]))[0]
            confidence = min(0.95, 0.4 + (0.1 * len(all_matches[top_type])))
            indicators = all_matches[top_type]
        else:
            top_type = "Information Disclosure"
            confidence = 0.2
            indicators = []

        return {
            "type": top_type,
            "confidence": confidence,
            "indicators": indicators,
            "affected_parameter": affected_parameter,
            "http_method": http_method,
            "endpoint": endpoint,
        }
    except Exception as exc:
        return {
            "type": "Information Disclosure",
            "confidence": 0.1,
            "indicators": [str(exc)],
            "affected_parameter": None,
            "http_method": None,
            "endpoint": None,
        }
