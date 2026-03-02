from datetime import datetime
from sqlalchemy.orm import Session
from database import Base, engine, SessionLocal
from models import User, Report


def create_demo_user(db: Session) -> User:
    u = db.query(User).filter(User.email == "demo@bugscribe.ai").first()
    if u:
        return u
    user = User(
        email="demo@bugscribe.ai",
        hashed_password="demo",  # demo placeholder; login path has demo fallback
        plan="free",
        reports_count=0,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def add_report(db: Session, user_id: int, title: str, vuln_type: str, severity: str, domain: str, desc: str, h1: str, bc: str, cvss_score: float, cvss_vector: str, bounty: str):
    r = Report(
        user_id=user_id,
        title=title,
        vulnerability_type=vuln_type,
        severity=severity,
        target_domain=domain,
        description=desc,
        raw_input=desc[:200] + " ...",
        generated_report_h1=h1,
        generated_report_bc=bc,
        cvss_score=cvss_score,
        cvss_vector=cvss_vector,
        estimated_bounty=bounty,
        status="generated",
        created_at=datetime.utcnow(),
    )
    db.add(r)
    db.commit()
    db.refresh(r)
    return r


def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        user = create_demo_user(db)
        samples = [
            {
                "title": "Stored XSS in comment field",
                "vuln_type": "XSS Stored",
                "severity": "Medium",
                "domain": "demo-site.com",
                "desc": "User input in comment field is rendered without escaping, allowing persistent script execution.",
                "h1": "# Stored XSS in comment field\n\n## Steps\n1. Submit <script>alert(1)</script>\n2. View as another user",
                "bc": "Title: Stored XSS\n\nSteps:\n1) Submit payload\n2) View page",
                "score": 6.1,
                "vector": "AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N",
                "bounty": "$300 - $2,000",
            },
            {
                "title": "IDOR exposes user PII via /api/profile/[id]",
                "vuln_type": "IDOR",
                "severity": "Medium",
                "domain": "demo-api.com",
                "desc": "Changing the numeric ID returns another user's profile with PII.",
                "h1": "# IDOR exposing PII\n\n## Steps\n1. GET /api/profile/2 while authenticated as user 1",
                "bc": "Title: IDOR\n\nSteps:\n1) Change ID\n2) Observe PII",
                "score": 6.5,
                "vector": "AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N",
                "bounty": "$300 - $2,000",
            },
            {
                "title": "SSRF in image upload endpoint",
                "vuln_type": "SSRF",
                "severity": "High",
                "domain": "img.demo.com",
                "desc": "Image URL fetcher allows internal address retrieval 169.254.169.254 via http fetch.",
                "h1": "# SSRF via image fetch\n\n## Steps\n1. Provide internal URL\n2. Observe response",
                "bc": "Title: SSRF\n\nSteps:\n1) Submit internal URL",
                "score": 7.5,
                "vector": "AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N",
                "bounty": "$1,000 - $7,000",
            },
            {
                "title": "SQL Injection in search parameter",
                "vuln_type": "SQL Injection",
                "severity": "High",
                "domain": "search.demo.com",
                "desc": "The search parameter is concatenated into SQL without proper parameterization.",
                "h1": "# SQLi in search\n\n## Steps\n1. q=' OR 1=1--",
                "bc": "Title: SQLi\n\nSteps:\n1) Inject payload",
                "score": 8.8,
                "vector": "AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H",
                "bounty": "$1,000 - $7,000",
            },
            {
                "title": "Authentication bypass via JWT none algorithm",
                "vuln_type": "Auth Bypass",
                "severity": "Critical",
                "domain": "auth.demo.com",
                "desc": "Accepting 'none' algorithm allows token forgery and access without signature.",
                "h1": "# Auth Bypass JWT none\n\n## Steps\n1. Use alg=none token",
                "bc": "Title: JWT none\n\nSteps:\n1) Provide unsigned token",
                "score": 9.1,
                "vector": "AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:N",
                "bounty": "$3,000 - $15,000",
            },
        ]
        for s in samples:
            add_report(
                db,
                user.id,
                s["title"],
                s["vuln_type"],
                s["severity"],
                s["domain"],
                s["desc"],
                s["h1"],
                s["bc"],
                s["score"],
                s["vector"],
                s["bounty"],
            )
        print("Demo data seeded. User: demo@bugscribe.ai / demo123")
    finally:
        db.close()


if __name__ == "__main__":
    main()
