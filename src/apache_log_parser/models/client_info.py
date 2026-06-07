from dataclasses import dataclass


@dataclass(frozen=True)
class ClientInfo:
    operating_system: str
    browser: str
