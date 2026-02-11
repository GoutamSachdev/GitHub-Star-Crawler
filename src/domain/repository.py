from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict

class Repository(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: Optional[int] = None
    node_id: str  # GitHub's GraphQL ID
    name_with_owner: str
    url: str
    description: Optional[str] = None
    created_at: Optional[datetime] = None
