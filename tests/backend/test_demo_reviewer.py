"""The one-click demo reviewer sign-in: off by default, reviewer accounts only."""

from collections.abc import Iterator

import httpx
import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from returnguard.auth import SESSION_COOKIE
from returnguard.config import get_settings
from returnguard.models import AuditLog, Role

from .factories import make_user

pytestmark = pytest.mark.db

DEMO_EMAIL = "demo-reviewer@example.com"


@pytest.fixture
def demo_on(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    monkeypatch.setenv("DEMO_REVIEWER_EMAIL", DEMO_EMAIL)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


async def test_off_by_default(db_client: httpx.AsyncClient, db_session: AsyncSession) -> None:
    await make_user(db_session, Role.REVIEWER, email=DEMO_EMAIL)

    assert (await db_client.get("/api/auth/demo-reviewer")).json() == {
        "enabled": False,
        "display_name": None,
    }
    res = await db_client.post("/api/auth/demo-reviewer")
    assert res.status_code == 404
    assert SESSION_COOKIE not in res.cookies


@pytest.mark.usefixtures("demo_on")
async def test_signs_in_the_configured_reviewer_and_is_audited(
    db_client: httpx.AsyncClient, db_session: AsyncSession
) -> None:
    user = await make_user(db_session, Role.REVIEWER, email=DEMO_EMAIL)

    state = (await db_client.get("/api/auth/demo-reviewer")).json()
    assert state == {"enabled": True, "display_name": user.display_name}

    res = await db_client.post("/api/auth/demo-reviewer")
    assert res.status_code == 200
    assert res.json()["user"]["role"] == "reviewer"
    assert res.cookies[SESSION_COOKIE]

    me = await db_client.get("/api/auth/me")
    assert me.json()["user"]["id"] == str(user.id)
    queue = await db_client.get("/api/review/queue")
    assert queue.status_code == 200

    actions = (
        await db_session.scalars(select(AuditLog.action).where(AuditLog.actor_user_id == user.id))
    ).all()
    assert "auth.demo_login" in actions


@pytest.mark.usefixtures("demo_on")
@pytest.mark.parametrize("role", [Role.ADMIN, Role.CUSTOMER])
async def test_never_signs_in_a_non_reviewer(
    db_client: httpx.AsyncClient, db_session: AsyncSession, role: Role
) -> None:
    await make_user(db_session, role, email=DEMO_EMAIL)

    assert (await db_client.get("/api/auth/demo-reviewer")).json()["enabled"] is False
    assert (await db_client.post("/api/auth/demo-reviewer")).status_code == 404


@pytest.mark.usefixtures("demo_on")
async def test_inactive_or_missing_reviewer_is_off(
    db_client: httpx.AsyncClient, db_session: AsyncSession
) -> None:
    assert (await db_client.post("/api/auth/demo-reviewer")).status_code == 404

    await make_user(db_session, Role.REVIEWER, email=DEMO_EMAIL, is_active=False)
    assert (await db_client.post("/api/auth/demo-reviewer")).status_code == 404
