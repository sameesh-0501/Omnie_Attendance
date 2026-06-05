from pydantic import BaseModel


class CurrentUser(BaseModel):
    id: str
    name: str
    email: str | None = None
    tenant_id: str | None = None
