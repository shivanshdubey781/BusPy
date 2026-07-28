import csv
import io
import json
from pathlib import Path
from fastapi import Depends, HTTPException
from fastapi.responses import Response, StreamingResponse

from app.repositories.base import InvalidJSONError, MissingJSONError
from app.repositories.report_repository import ReportRepository
from app.schemas.report import ReportContent, ReportItem, ReportList

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def get_report_repository() -> ReportRepository:
    return ReportRepository()


def flatten_json_to_rows(data: dict | list, prefix: str = "") -> list[tuple[str, str]]:
    rows = []
    if isinstance(data, dict):
        for k, v in data.items():
            key_name = f"{prefix}.{k}" if prefix else str(k)
            if isinstance(v, (dict, list)):
                rows.extend(flatten_json_to_rows(v, key_name))
            else:
                rows.append((key_name, str(v) if v is not None else ""))
    elif isinstance(data, list):
        for i, item in enumerate(data):
            key_name = f"{prefix}[{i}]"
            if isinstance(item, (dict, list)):
                rows.extend(flatten_json_to_rows(item, key_name))
            else:
                rows.append((key_name, str(item) if item is not None else ""))
    return rows


class ReportService:
    def __init__(self, repository: ReportRepository) -> None:
        self.repository = repository
        self.project_root = repository.project_root

    def list_reports(self) -> ReportList:
        try:
            dataset = self.repository.get_dashboard_dataset()
        except MissingJSONError as exc:
            raise HTTPException(status_code=404, detail=f"Missing JSON: {exc.path.name}") from exc
        except InvalidJSONError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        output_files = dataset.get("metadata", {}).get("output_files", [])
        reports = [
            ReportItem(name=output_file, category="Frozen Analytics Output", status="available")
            for output_file in output_files
            if isinstance(output_file, str)
        ]
        return ReportList(reports=reports)

    def resolve_target_path(self, file_path: str) -> Path:
        clean_path = file_path.strip().lstrip("/")
        search_candidates = [
            self.project_root / clean_path,
            self.project_root / "PDP" / "Package-2" / "ICVMSP" / clean_path,
            self.project_root / "PDP" / "Package-2" / "ICVMSP" / "05_ECR" / clean_path,
            self.project_root / "PDP" / "Package-2" / "ICVMSP" / "07_Deliverables" / clean_path,
            self.project_root / "PDP" / "Package-2" / "ICVMSP" / "04_PMDB" / clean_path,
        ]
        for candidate in search_candidates:
            if candidate.exists() and candidate.is_file():
                return candidate

        filename = Path(clean_path).name
        matches = [p for p in self.project_root.rglob(filename) if p.is_file() and not p.name.startswith(".")]
        if matches:
            return matches[0]

        raise HTTPException(status_code=404, detail=f"Report file not found: {file_path}")

    def get_report_content(self, file_path: str) -> ReportContent:
        target_path = self.resolve_target_path(file_path)
        try:
            content = target_path.read_text(encoding="utf-8")
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Failed to read report file: {exc}") from exc

        filename = target_path.name
        content_type = "json" if filename.endswith(".json") else "markdown" if filename.endswith(".md") else "text"
        return ReportContent(
            path=file_path,
            filename=filename,
            content=content,
            content_type=content_type,
        )

    def get_report_csv(self, file_path: str) -> Response:
        target_path = self.resolve_target_path(file_path)
        raw_text = target_path.read_text(encoding="utf-8")
        output = io.StringIO()
        writer = csv.writer(output)

        if target_path.suffix == ".json":
            try:
                data = json.loads(raw_text)
                writer.writerow(["Metric / Property Path", "Value"])
                rows = flatten_json_to_rows(data)
                for k, v in rows:
                    writer.writerow([k, v])
            except Exception:
                writer.writerow(["Line", "Content"])
                for idx, line in enumerate(raw_text.splitlines(), 1):
                    writer.writerow([idx, line])
        else:
            writer.writerow(["Line", "Content"])
            for idx, line in enumerate(raw_text.splitlines(), 1):
                writer.writerow([idx, line])

        filename = f"{target_path.stem}.csv"
        return Response(
            content=output.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    def get_report_pdf(self, file_path: str) -> Response:
        target_path = self.resolve_target_path(file_path)
        raw_text = target_path.read_text(encoding="utf-8")

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36,
        )
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "ReportTitle",
            parent=styles["Heading1"],
            fontSize=16,
            leading=20,
            textColor=colors.HexColor("#0F172A"),
            spaceAfter=6,
        )
        subtitle_style = ParagraphStyle(
            "ReportSubtitle",
            parent=styles["Normal"],
            fontSize=9,
            leading=12,
            textColor=colors.HexColor("#475569"),
            spaceAfter=12,
        )
        code_style = ParagraphStyle(
            "CodeBlock",
            parent=styles["Code"],
            fontSize=8,
            leading=10,
            fontName="Helvetica",
            textColor=colors.HexColor("#1E293B"),
            spaceAfter=6,
        )

        story = []

        # Document Header
        story.append(Paragraph("M/S EVOLET HEALTHCARE PVT LTD", title_style))
        story.append(Paragraph(f"Engineering Deliverable Report — <b>{target_path.name}</b>", subtitle_style))
        story.append(Paragraph(f"File Path: {file_path}", subtitle_style))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1"), spaceAfter=12))

        if target_path.suffix == ".json":
            try:
                data = json.loads(raw_text)
                rows = flatten_json_to_rows(data)
                table_data = [["Metric / Property Path", "Value"]]
                for k, v in rows[:80]:  # limit for PDF presentation
                    table_data.append([Paragraph(k, code_style), Paragraph(str(v)[:100], code_style)])

                t = Table(table_data, colWidths=[240, 300])
                t.setStyle(
                    TableStyle(
                        [
                            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
                            ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
                            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                            ("FONTSIZE", (0, 0), (-1, 0), 9),
                            ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
                            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
                            ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ]
                    )
                )
                story.append(t)
            except Exception:
                for line in raw_text.splitlines()[:150]:
                    story.append(Paragraph(line.replace(" ", "&nbsp;"), code_style))
        else:
            for line in raw_text.splitlines()[:150]:
                story.append(Paragraph(line.replace(" ", "&nbsp;"), code_style))

        doc.build(story)
        pdf_bytes = buffer.getvalue()
        buffer.close()

        filename = f"{target_path.stem}.pdf"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )


def get_report_service(repository: ReportRepository = Depends(get_report_repository)) -> ReportService:
    return ReportService(repository)
