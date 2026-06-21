from pydantic import BaseModel, ConfigDict

from app.models import ProjectRole


class MemberAdd(BaseModel):
    user_id: int
    role: ProjectRole = ProjectRole.member


class MemberRoleUpdate(BaseModel):
    role: ProjectRole


class MemberResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    project_id: int
    role: ProjectRole