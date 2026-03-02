from typing import Dict
import re

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Report
from routes.auth import get_current_user

router = APIRouter()


def _midpoint_bounty(bounty: str) -> float:
    try:
        nums = re.findall(r"\$?([\d,]+)", bounty or "")
        if len(nums) >= 2:
            a = float(nums[0].replace(",", ""))
            b = float(nums[1].replace(",", ""))
            return (a + b) / 2.0
        if len(nums) == 1:
            return float(nums[0].replace(",", ""))
    except Exception:
        pass
    return 0.0


@router.get("")
def stats(db: Session = Depends(get_db), current_user=Depends(get_current_user)) -> Dict[str, object]:
    """Return aggregate stats for the current user."""
    try:
        q = db.query(Report).filter(Report.user_id == current_user.id).all()
        total = len(q)
        sev_counts = {"Critical": 0, "High": 0, "Medium": 0, "Low": 0}
        total_bounty = 0.0
        from datetime import datetime
        now = datetime.utcnow()
        this_month = [r for r in q if r.created_at.year == now.year and r.created_at.month == now.month]
        for r in q:
            sev_counts[r.severity] = sev_counts.get(r.severity, 0) + 1
            total_bounty += _midpoint_bounty(r.estimated_bounty or "")
        return {
            "total_reports": total,
            "critical_count": sev_counts.get("Critical", 0),
            "high_count": sev_counts.get("High", 0),
            "medium_count": sev_counts.get("Medium", 0),
            "estimated_total_bounty": round(total_bounty, 2),
            "reports_this_month": len(this_month),
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
