from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException

from backend.api.features.tasks import planning_model
from backend.api.features.tasks.recommendations import OwnerRecommendation


@pytest.mark.parametrize("organization_id", [None, "saved-org"])
@pytest.mark.asyncio
async def test_background_planning_checks_owner_admission_before_model_work(
    monkeypatch,
    organization_id,
):
    admission = AsyncMock(side_effect=HTTPException(402, "Plan required"))
    provider = AsyncMock()
    monkeypatch.setattr(planning_model, "enforce_entitlement", admission)
    monkeypatch.setattr(planning_model, "call_provider", provider)

    with pytest.raises(HTTPException) as raised:
        await planning_model.planning_completion(
            "Choose an owner",
            {},
            OwnerRecommendation,
            user_id="saved-owner",
            organization_id=organization_id,
        )

    assert raised.value.status_code == 402
    admission.assert_awaited_once_with("saved-owner", organization_id)
    provider.assert_not_awaited()
