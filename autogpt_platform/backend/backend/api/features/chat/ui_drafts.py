from typing import Annotated

from autogpt_libs import auth
from fastapi import APIRouter, Depends, Path, Query, Security

from backend.api.features.chat.routes import (
    _validate_and_get_session,
    _validate_and_get_writable_session,
)
from backend.copilot.ui_drafts import (
    UIDraftResponse,
    UIDraftWrite,
    read_draft,
    write_draft,
)
from backend.copilot.ui_view_files import (
    SavedUIViewResponse,
    UIDraftSaveRequest,
    save_draft_as_file,
)
from backend.data.entitlement import enforce_payment_paywall

router = APIRouter(tags=["chat"], dependencies=[Security(auth.requires_user)])
ViewID = Annotated[str, Path(pattern=r"^[a-zA-Z][a-zA-Z0-9_-]{0,79}$")]
UserID = Annotated[str, Security(auth.get_user_id)]
Context = Annotated[auth.RequestContext, Security(auth.get_request_context)]


@router.get("/sessions/{session_id}/ui-drafts/{view_id}")
async def get_ui_draft(
    session_id: str,
    view_id: ViewID,
    user_id: UserID,
    tool_call_id: Annotated[str, Query(min_length=1, max_length=256)],
    ctx: Context,
) -> UIDraftResponse:
    await _validate_and_get_session(session_id, user_id, ctx, participants=True)
    return await read_draft(user_id, session_id, view_id, tool_call_id)


@router.put("/sessions/{session_id}/ui-drafts/{view_id}")
async def save_ui_draft(
    session_id: str,
    view_id: ViewID,
    user_id: UserID,
    request: UIDraftWrite,
    ctx: Context,
) -> UIDraftResponse:
    await _validate_and_get_writable_session(session_id, user_id, ctx)
    return await write_draft(user_id, session_id, view_id, request)


@router.post(
    "/sessions/{session_id}/ui-drafts/{view_id}/save",
    dependencies=[Depends(enforce_payment_paywall)],
    responses={
        404: {"description": "View not found"},
        409: {"description": "A file with this name already exists"},
    },
)
async def save_ui_draft_to_file(
    session_id: str,
    view_id: ViewID,
    user_id: UserID,
    request: UIDraftSaveRequest,
    ctx: Context,
) -> SavedUIViewResponse:
    """Save the newest revision of a chat view as a workspace file; its edits
    move onto the file. Saving an already saved view returns that file."""
    await _validate_and_get_writable_session(session_id, user_id, ctx)
    return await save_draft_as_file(user_id, session_id, view_id, request)
