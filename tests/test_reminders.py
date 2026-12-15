"""SQLite returns naive timestamps even for timezone=True columns."""
from datetime import datetime, timedelta, UTC
from unittest.mock import patch

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from poke_pon_bot.db.base import Base
from poke_pon_bot.models.pokedollars import UserPokedollars
from poke_pon_bot.models.user_web_preferences import UserWebPreferences
from poke_pon_bot.services.engagement_reminders import process_engagement_reminders


@pytest.mark.asyncio
async def test_reminder_cooldowns_survive_sqlite_roundtrip():
    engine = create_async_engine("sqlite+aiosqlite://")
    factory = async_sessionmaker(engine)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    past = datetime.now(UTC) - timedelta(days=1)
    async with factory() as session:
        session.add_all([
            UserPokedollars(discord_user_id=1, last_drop_at=past),
            UserPokedollars(discord_user_id=2),
            UserWebPreferences(discord_user_id=1, notify_drop=True, notify_vote=True,
                               drop_reminder_sent_at=past, vote_reminder_sent_at=past),
        ])
        await session.commit()
    with patch("poke_pon_bot.services.engagement_reminders.schedule_notification") as notify:
        for expected in [2, 0]:
            count = await process_engagement_reminders(
                None, factory, drop_cooldown_base_seconds=60,
                drop_cooldown_premium_seconds=30, drop_boost_test_user_ids=frozenset({1}),
                topgg_vote_url="", web_frontend_url="https://example.test"
            )
            assert count == expected
        assert {c.kwargs["kind"] for c in notify.call_args_list} == {"vote_reminder", "drop_ready"}
        assert all(c.kwargs["user_id"] == 1 for c in notify.call_args_list)
    async with factory() as session:
        assert not (await session.get(UserWebPreferences, 2)).notify_vote
    await engine.dispose()
