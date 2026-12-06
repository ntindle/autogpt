from unittest.mock import AsyncMock, MagicMock

import pytest

from backend.api.features.tasks import planning_refresh
from backend.api.features.tasks.planning_refresh_db import PlanningUser


@pytest.fixture
def tasks(mocker):
    db = MagicMock()
    db.workspace_task_planning_users = AsyncMock(
        return_value=[
            PlanningUser(user_id="paid", organization_id="org-a"),
            PlanningUser(user_id="unpaid", organization_id="org-b"),
        ]
    )
    db.reconsider_workspace_task_plans = AsyncMock(return_value=[])
    mocker.patch.object(planning_refresh, "tasks_db", return_value=db)
    return db


@pytest.mark.asyncio
async def test_the_planner_skips_owners_without_a_plan(tasks, mocker):
    paywalled = mocker.patch.object(
        planning_refresh,
        "is_user_paywalled",
        AsyncMock(side_effect=lambda user_id, org_id: user_id == "unpaid"),
    )

    await planning_refresh.reconsider_unassigned_workspace_tasks()

    paywalled.assert_any_await("unpaid", "org-b")
    tasks.reconsider_workspace_task_plans.assert_awaited_once_with(
        "paid", organization_id="org-a"
    )


@pytest.mark.asyncio
async def test_the_planner_skips_an_owner_whose_plan_it_cannot_read(tasks, mocker):
    mocker.patch.object(
        planning_refresh,
        "is_user_paywalled",
        AsyncMock(side_effect=ConnectionError("database manager unavailable")),
    )

    await planning_refresh.reconsider_unassigned_workspace_tasks("paid", "org-a")

    tasks.reconsider_workspace_task_plans.assert_not_awaited()
