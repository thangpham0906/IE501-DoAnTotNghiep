"""Route GET /api/models (§4.6)."""

from fastapi import APIRouter, Request

from src.web_app.core.schemas import ModelItem, ModelsResponse
from src.web_app.services.supervisor import EngineSupervisor

router = APIRouter()


@router.get("/models", response_model=ModelsResponse)
async def get_models(request: Request) -> ModelsResponse:
    """Trả về danh sách bundle mô hình đang phục vụ (§4.6)."""
    supervisor: EngineSupervisor = request.app.state.supervisor

    if not supervisor.is_translation_ready():
        return ModelsResponse(models=[])
    return ModelsResponse(models=[ModelItem.model_validate(info, from_attributes=True) for info in supervisor.model_list])
