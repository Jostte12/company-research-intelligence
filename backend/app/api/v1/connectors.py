from typing import Annotated

from fastapi import APIRouter, Depends

from app.connectors.registry import ConnectorRegistry, get_registry
from app.core.errors import success

router = APIRouter(prefix="/connectors")


@router.get("")
def list_connectors(registry: Annotated[ConnectorRegistry, Depends(get_registry)]):
    return success([connector.descriptor.as_dict() for connector in registry.list()])
