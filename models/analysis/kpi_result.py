from dataclasses import dataclass

@dataclass(slots=True)
class KPIResult:

    factory_efficiency: float = 0.0

    bottleneck: str = ""
