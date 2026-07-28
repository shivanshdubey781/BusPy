from pydantic import BaseModel


class ReportItem(BaseModel):
    name: str
    category: str
    status: str


class ReportList(BaseModel):
    reports: list[ReportItem]


class ReportContent(BaseModel):
    path: str
    filename: str
    content: str
    content_type: str
