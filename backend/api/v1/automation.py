"""
Desktop Automation API.
"""
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Any, Dict

from services.automation_service import automation_service

router = APIRouter()


class AutomationRequest(BaseModel):
    action: str
    params: Dict[str, Any] = {}
    confirmed: bool = False


@router.post("/execute")
async def execute_automation(request: AutomationRequest):
    """Execute a desktop automation action."""
    result = await automation_service.execute_action(
        action=request.action,
        params=request.params,
        confirmed=request.confirmed,
    )
    return result
