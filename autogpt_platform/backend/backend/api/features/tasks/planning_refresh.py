import asyncio
import logging

from backend.api.features.tasks.decomposition import generate_task_breakdown
from backend.api.features.tasks.planning_refresh_db import PlanningUser
from backend.api.features.tasks.recommendations import generate_task_suggestion
from backend.data.db_accessors import tasks_db
from backend.data.entitlement import is_user_paywalled

logger = logging.getLogger(__name__)


async def reconsider_unassigned_workspace_tasks(
    user_id: str | None = None, organization_id: str | None = None
) -> None:
    users = (
        [PlanningUser(user_id=user_id, organization_id=organization_id)]
        if user_id
        else await tasks_db().workspace_task_planning_users()
    )
    semaphore = asyncio.Semaphore(3)

    async def refresh_user(scope: PlanningUser) -> None:
        owner = scope.user_id
        async with semaphore:
            try:
                # The planning model runs on the platform's key. Checked before
                # any plan is claimed, so an owner without a plan has no task
                # left waiting on a suggestion; a failed lookup skips them too.
                if await is_user_paywalled(owner, scope.organization_id):
                    return
                jobs = await tasks_db().reconsider_workspace_task_plans(
                    owner, organization_id=scope.organization_id
                )
                operations = []
                for job in jobs:
                    if job.owner:
                        operations.append(generate_task_suggestion(owner, job.task))
                    if job.breakdown:
                        operations.append(generate_task_breakdown(owner, job.task))
                await asyncio.gather(*operations)
            except Exception:
                logger.exception(
                    "Could not reconsider unassigned task plans for user %s", owner
                )

    await asyncio.gather(*(refresh_user(owner) for owner in users))
