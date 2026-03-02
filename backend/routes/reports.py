from typing import Dict, List, Optional
import hashlib
import re
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from core.ai_engine import generate_report
from core.cvss_engine import calculate_cvss
from core.pdf_generator import generate_pdf
from core.report_formatter import format_bugcrowd, format_generic, format_hackerone
from core.vuln_classifier import classify_vulnerability
from database import get_db
from models import Report
from routes.auth import get_current_user

router = APIRouter()


class ReportGenerateRequest(BaseModel):
    raw_input: str
    target_domain: str
    platform: str
    user_notes: Optional[str] = None


class ReportSummary(BaseModel):
    id: int
    title: str
    severity: str
    created_at: str


def _valid_domain(domain: str) -> bool:
    """Basic domain validation."""
    try:
        pattern = r"^(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}$"
        return re.match(pattern, domain) is not None
    except Exception:
        return False


def _today_utc() -> datetime:
    return datetime.now(timezone.utc).date()


@router.post("/generate")
async def generate_report_endpoint(
    payload: ReportGenerateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> Dict[str, object]:
    """Generate a bug bounty report and save it."""
    try:
        if len(payload.raw_input or "") < 50:
            raise HTTPException(status_code=422, detail="raw_input must be at least 50 characters")
        if not _valid_domain(payload.target_domain):
            raise HTTPException(status_code=422, detail="target_domain must be a valid domain")
        if payload.platform not in {"hackerone", "bugcrowd", "generic"}:
            raise HTTPException(status_code=422, detail="platform must be hackerone, bugcrowd, or generic")

        if current_user.plan == "free":
            start_of_day = datetime.combine(_today_utc(), datetime.min.time(), tzinfo=timezone.utc)
            count_today = (
                db.query(Report)
                .filter(Report.user_id == current_user.id, Report.created_at >= start_of_day)
                .count()
            )
            if count_today >= 10:
                raise HTTPException(status_code=429, detail="Daily generation limit reached for free plan")

        incoming_hash = hashlib.sha256((payload.raw_input or "").encode("utf-8")).hexdigest()
        cached = None
        reports_same_user = db.query(Report).filter(Report.user_id == current_user.id).all()
        for r in reports_same_user:
            try:
                h = hashlib.sha256((r.raw_input or "").encode("utf-8")).hexdigest()
                if h == incoming_hash:
                    cached = r
                    break
            except Exception:
                continue

        if cached:
            return {
                "id": cached.id,
                "title": cached.title,
                "vulnerability_type": cached.vulnerability_type,
                "severity": cached.severity,
                "cvss": {"score": cached.cvss_score, "vector": cached.cvss_vector, "severity": cached.severity, "estimated_bounty": cached.estimated_bounty},
                "classification": {"type": cached.vulnerability_type, "confidence": 0.9, "indicators": []},
                "ai_output": {"title": cached.title, "vulnerability_summary": cached.description},
                "report_h1": cached.generated_report_h1,
                "report_bc": cached.generated_report_bc,
                "report_generic": cached.generated_report_h1,
                "estimated_bounty": cached.estimated_bounty,
                "cached": True,
            }

        classification = classify_vulnerability(payload.raw_input)
        cvss = calculate_cvss(classification["type"], payload.raw_input, {})
        ai_output = await generate_report(
            {
                "raw_input": payload.raw_input,
                "vuln_type": classification["type"],
                "cvss_score": cvss["score"],
                "cvss_vector": cvss["vector"],
                "target_domain": payload.target_domain,
                "user_provided_details": payload.user_notes or "",
            }
        )

        h1_formatted = format_hackerone(ai_output, cvss)
        bc_formatted = format_bugcrowd(ai_output, cvss)
        generic_formatted = format_generic(ai_output, cvss)

        report = Report(
            user_id=current_user.id,
            title=str(ai_output.get("title", "Vulnerability Report")),
            vulnerability_type=classification["type"],
            severity=cvss["severity"],
            target_domain=payload.target_domain,
            description=str(ai_output.get("vulnerability_summary", "")),
            raw_input=payload.raw_input,
            generated_report_h1=h1_formatted,
            generated_report_bc=bc_formatted,
            cvss_score=cvss["score"],
            cvss_vector=cvss["vector"],
            estimated_bounty=cvss["estimated_bounty"],
            status="generated",
        )
        db.add(report)
        current_user.reports_count += 1
        db.commit()
        db.refresh(report)

        response_report = {
            "id": report.id,
            "title": report.title,
            "vulnerability_type": report.vulnerability_type,
            "severity": report.severity,
            "cvss": cvss,
            "classification": classification,
            "ai_output": ai_output,
            "report_h1": h1_formatted,
            "report_bc": bc_formatted,
            "report_generic": generic_formatted,
            "estimated_bounty": report.estimated_bounty,
        }
        return response_report
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/", response_model=List[ReportSummary])
def list_reports(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> List[ReportSummary]:
    """List report summaries for the current user."""
    try:
        reports = (
            db.query(Report)
            .filter(Report.user_id == current_user.id)
            .order_by(Report.created_at.desc())
            .all()
        )
        return [
            ReportSummary(
                id=report.id,
                title=report.title,
                severity=report.severity,
                created_at=report.created_at.isoformat(),
            )
            for report in reports
        ]
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/{report_id}")
def get_report(
    report_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> Dict[str, object]:
    """Return a full report by ID."""
    try:
        report = (
            db.query(Report)
            .filter(Report.id == report_id, Report.user_id == current_user.id)
            .first()
        )
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        return {
            "id": report.id,
            "title": report.title,
            "vulnerability_type": report.vulnerability_type,
            "severity": report.severity,
            "target_domain": report.target_domain,
            "description": report.description,
            "raw_input": report.raw_input,
            "generated_report_h1": report.generated_report_h1,
            "generated_report_bc": report.generated_report_bc,
            "cvss_score": report.cvss_score,
            "cvss_vector": report.cvss_vector,
            "estimated_bounty": report.estimated_bounty,
            "status": report.status,
            "created_at": report.created_at.isoformat(),
        }
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.post("/{report_id}/export/pdf")
def export_report_pdf(
    report_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> StreamingResponse:
    """Generate and download a PDF report."""
    try:
        report = (
            db.query(Report)
            .filter(Report.id == report_id, Report.user_id == current_user.id)
            .first()
        )
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        report_data = {
            "report_id": report.id,
            "title": report.title,
            "severity": report.severity,
            "summary": report.description or "",
            "steps": report.generated_report_h1 or "",
            "poc": report.generated_report_bc or "",
            "impact": "",
            "component": report.target_domain or "",
            "remediation": "",
            "references": "",
            "cvss_score": report.cvss_score,
            "cvss_vector": report.cvss_vector,
        }
        pdf_bytes = generate_pdf(report_data, "")
        return StreamingResponse(
            iter([pdf_bytes]),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=report_{report.id}.pdf"},
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.delete("/{report_id}")
def delete_report(
    report_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> Dict[str, object]:
    """Delete a report by ID."""
    try:
        report = (
            db.query(Report)
            .filter(Report.id == report_id, Report.user_id == current_user.id)
            .first()
        )
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        db.delete(report)
        current_user.reports_count = max(0, current_user.reports_count - 1)
        db.commit()
        return {"status": "deleted", "report_id": report_id}
    except HTTPException:
        raise
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(exc)) from exc
