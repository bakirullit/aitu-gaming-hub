from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from common.models.audit import AuditLog


async def log_audit_event(
    session: AsyncSession,
    category: str,
    summary: str,
    actor_tg_id: int | None = None,
    actor_name: str | None = None,
    mc_nickname: str | None = None,
    commit: bool = False,
    target_tg_id: int | None = None,
) -> AuditLog:
    entry = AuditLog(
        category=category[:32],
        actor_tg_id=actor_tg_id,
        target_tg_id=target_tg_id,
        actor_name=actor_name[:128] if actor_name else None,
        mc_nickname=mc_nickname[:32] if mc_nickname else None,
        summary=summary,
    )
    session.add(entry)
    if commit:
        await session.commit()
    else:
        await session.flush()
    return entry


async def query_audit_logs(
    session: AsyncSession,
    categories: list[str] | None = None,
    limit: int = 8,
    offset: int = 0,
) -> tuple[list[AuditLog], int]:
    stmt = select(AuditLog)
    if categories:
        stmt = stmt.where(AuditLog.category.in_(categories))

    total = (await session.execute(select(func.count()).select_from(stmt.subquery()))).scalar_one()
    rows = (
        await session.execute(
            stmt.order_by(AuditLog.created_at.desc(), AuditLog.id.desc()).limit(limit).offset(offset)
        )
    ).scalars().all()
    return list(rows), int(total)

