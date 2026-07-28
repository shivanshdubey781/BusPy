from dataclasses import dataclass


@dataclass(frozen=True)
class PortalModule:
    key: str
    label: str
    route: str
