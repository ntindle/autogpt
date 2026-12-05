from uuid import uuid4

import pytest_asyncio

from backend.data import db


@pytest_asyncio.fixture
async def owner():
    # The session's shared client: disconnecting it here would leave every
    # later test in the run without a database.
    connected = db.is_connected()
    if not connected:
        await db.connect()
    user_id = str(uuid4())
    await db.prisma.user.create(
        data={"id": user_id, "email": f"{user_id}@tasks.example.invalid"}
    )
    yield user_id
    await db.prisma.user.delete(where={"id": user_id})
    if not connected:
        await db.disconnect()
