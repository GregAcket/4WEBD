import uuid
from typing import Annotated, Optional

from fastapi import Depends, Header, HTTPException


def get_current_user_id(
    x_user_id: Annotated[Optional[str], Header()] = None,
) -> uuid.UUID:
    if not x_user_id:
        raise HTTPException(status_code=401, detail="Missing X-User-Id header")
    try:
        return uuid.UUID(x_user_id)
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid X-User-Id header")


def get_current_user_role(
    x_user_role: Annotated[Optional[str], Header()] = None,
) -> str:
    if not x_user_role:
        raise HTTPException(status_code=401, detail="Missing X-User-Role header")
    return x_user_role


def require_operator_or_admin(
    role: Annotated[str, Depends(get_current_user_role)],
) -> str:
    if role not in ("Operator", "Admin"):
        raise HTTPException(status_code=403, detail="Operator or Admin role required")
    return role


CurrentUserDep = Annotated[uuid.UUID, Depends(get_current_user_id)]
OperatorOrAdminDep = Annotated[str, Depends(require_operator_or_admin)]
