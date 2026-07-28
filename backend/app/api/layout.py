from pathlib import Path

from fastapi import APIRouter, HTTPException, Request, Response

from app.svg.metadata_loader import SvgMetadataLoader


router = APIRouter()


@router.get("/layout", response_class=Response)
def get_layout(request: Request) -> Response:
    layout_path = Path(__file__).resolve().parents[3] / "output" / "ga001.svg"
    if not layout_path.exists():
        raise HTTPException(status_code=404, detail="Factory layout SVG is not available.")

    svg = layout_path.read_text(encoding="utf-8")
    return Response(
        content=svg,
        media_type="image/svg+xml",
        headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"},
    )


@router.get("/layout/metadata")
def get_layout_metadata(request: Request) -> dict:
    metadata = SvgMetadataLoader().ensure_metadata()
    return metadata.model_dump(mode="json")


@router.get("/layout/metadata/validation")
def get_layout_metadata_validation(request: Request) -> dict:
    report = SvgMetadataLoader().validation_report()
    return report.model_dump(mode="json")
