from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response

from app.schemas.report import ReportContent, ReportList
from app.services.report_service import ReportService, get_report_service

router = APIRouter()


@router.get("", response_model=ReportList)
def list_reports(service: ReportService = Depends(get_report_service)) -> ReportList:
    return service.list_reports()


@router.get("/content", response_model=ReportContent)
@router.get("/view", response_model=ReportContent)
def get_report_content(path: str = Query(..., description="Path to report file"), service: ReportService = Depends(get_report_service)) -> ReportContent:
    return service.get_report_content(path)


@router.get("/pdf")
def get_report_pdf(path: str = Query(..., description="Path to report file"), service: ReportService = Depends(get_report_service)) -> Response:
    return service.get_report_pdf(path)


@router.get("/csv")
def get_report_csv(path: str = Query(..., description="Path to report file"), service: ReportService = Depends(get_report_service)) -> Response:
    return service.get_report_csv(path)
