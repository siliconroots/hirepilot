from abc import ABC, abstractmethod

from app.schemas.dto import JobCreate, SearchRequest


class JobSource(ABC):
    name: str

    @abstractmethod
    async def search(self, request: SearchRequest) -> list[JobCreate]:
        """Return normalized jobs. Implementations must not apply."""


def build_external_id(source: str, company: str, role: str, url: str) -> str:
    return f"{source}:{company.lower()}:{role.lower()}:{abs(hash(url))}"
