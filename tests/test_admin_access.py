from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock

import jwt
import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from common.config import settings
from common.database.base import Base
from common.enums import StaffRole
from common.models.pending_staff import PendingStaffMember
from common.models.user import User
from core.lifespan import runtime
from main import app
from services.user_service import UserService
from web.api.dependencies import get_db_session


def _token(telegram_id: int) -> str:
    return jwt.encode(
        {"sub": str(telegram_id), "exp": datetime.now(timezone.utc) + timedelta(hours=1)},
        settings.JWT_SECRET,
        algorithm="HS256",
    )


@pytest.fixture
async def access_db():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async def override_get_db_session():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db_session] = override_get_db_session
    async with session_factory() as session:
        session.add_all([
            User(telegram_id=1, username="head", role="head_admin", roles=["head_admin"], is_verified=True),
            User(telegram_id=2, username="disc", role="staff", roles=["discipline_admin"], is_verified=True),
            User(telegram_id=3, username="smm", role="staff", roles=["smm"], is_verified=True),
            User(telegram_id=4, username="designer", role="student", staff_role=StaffRole.DESIGNER, is_verified=True),
            User(telegram_id=5, username="player", role="student", is_verified=True),
        ])
        await session.commit()
    yield session_factory
    app.dependency_overrides.clear()
    await engine.dispose()


def test_plain_staff_is_not_admin():
    assert not User(telegram_id=1, role="staff", roles=["smm"]).is_admin
    assert not User(telegram_id=2, role="student", staff_role=StaffRole.DESIGNER).is_admin
    assert User(telegram_id=3, role="staff", roles=["discipline_admin"]).is_admin
    assert User(telegram_id=4, role="head_admin").is_admin
    assert User(telegram_id=5, role="HEAD_ADMIN").is_head_admin
    assert not User(telegram_id=6, role="staff", roles=["discipline_admin"]).can_view_ips


@pytest.mark.asyncio
async def test_admin_panel_rejects_plain_staff(access_db):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        for tg_id in (3, 4, 5):
            res = await ac.get("/api/admin/users", headers={"Authorization": f"Bearer {_token(tg_id)}"})
            assert res.status_code == 403, tg_id
        for tg_id in (1, 2):
            res = await ac.get("/api/admin/users", headers={"Authorization": f"Bearer {_token(tg_id)}"})
            assert res.status_code == 200, tg_id


@pytest.mark.asyncio
async def test_only_head_admin_changes_roles(access_db, monkeypatch):
    monkeypatch.setattr(runtime, "redis", AsyncMock())
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        res = await ac.patch(
            "/api/admin/users/2/role",
            json={"role": "head_admin", "roles": ["head_admin"]},
            headers={"Authorization": f"Bearer {_token(2)}"},
        )
        assert res.status_code == 403

        res = await ac.patch(
            "/api/admin/users/5/role",
            json={"role": "staff", "roles": ["smm"]},
            headers={"Authorization": f"Bearer {_token(1)}"},
        )
        assert res.status_code == 200
        assert res.json()["roles"] == ["smm"]


@pytest.mark.asyncio
async def test_pending_role_not_claimed_by_unverified_email(access_db):
    async with access_db() as session:
        session.add(PendingStaffMember(
            first_name="Real",
            last_name="Person",
            staff_role=StaffRole.HEAD_ADMIN,
            email="real.person@gmail.com",
            corp_email="231145@astanait.edu.kz",
            barcode="231145",
        ))
        attacker = User(
            telegram_id=42,
            username="attacker",
            email="real.person@gmail.com",
            barcode="231145",
            role="guest",
            is_verified=False,
        )
        session.add(attacker)
        await session.commit()

        claimed = await UserService(session).claim_pending_role_if_exists(attacker)
        assert claimed is False
        assert not attacker.is_admin
