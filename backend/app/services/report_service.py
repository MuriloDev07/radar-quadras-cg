from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.report import Report
from app.schemas.report import ReportCreate


def create_report(db: Session, court_id: int, payload: ReportCreate) -> Report:
    clean_description = payload.description.strip()

    existing_open_report = db.scalar(
        select(Report).where(
            Report.court_id == court_id,
            Report.category == payload.category,
            Report.description.ilike(clean_description),
            Report.is_resolved.is_(False),
        )
    )

    if existing_open_report:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe um alerta em aberto idêntico para esta quadra.",
        )

    report = Report(
        court_id=court_id,
        category=payload.category,
        description=clean_description,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


def list_court_reports(
    db: Session, court_id: int, include_resolved: bool = False
) -> list[Report]:
    stmt = select(Report).where(Report.court_id == court_id)

    if not include_resolved:
        stmt = stmt.where(Report.is_resolved.is_(False))

    stmt = stmt.order_by(Report.created_at.desc())
    return list(db.scalars(stmt).all())


def resolve_report(db: Session, report_id: int) -> Report:
    report = db.get(Report, report_id)
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Reporte com id {report_id} não encontrado.",
        )

    report.is_resolved = True
    db.commit()
    db.refresh(report)
    return report
