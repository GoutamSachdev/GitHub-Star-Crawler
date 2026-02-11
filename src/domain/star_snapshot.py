from datetime import datetime
from pydantic import BaseModel, ConfigDict

class StarSnapshot(BaseModel):
    model_config = ConfigDict(frozen=True)

    repository_node_id: str
    star_count: int
    captured_at: datetime
