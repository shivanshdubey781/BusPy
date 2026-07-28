from pydantic import BaseModel


class VersionResponse(BaseModel):
    portal_version: str
    architecture_version: str
    architecture_status: str
