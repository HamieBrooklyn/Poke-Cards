"""One read-only view of a player's collection for Discord and the website."""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from poke_pon_bot.models.card import Card
from poke_pon_bot.models.inventory import UserCardInstance as Copy
from poke_pon_bot.models.pack_instance import UserPackInstance as Pack
from poke_pon_bot.services.collection_visibility import user_instance_not_in_active_auction
from poke_pon_bot.services.excluded_sets import excluded_set_clause


async def collector_summary(db: AsyncSession, user_id: int) -> dict:
    copies, unique, favorites, graded = (await db.execute(
        select(func.count(Copy.id), func.count(func.distinct(Copy.card_id)),
               func.count(Copy.id).filter(Copy.is_favorite.is_(True)), func.count(Copy.grade))
        .where(Copy.discord_user_id == user_id, user_instance_not_in_active_auction())
    )).one()
    unopened = await db.scalar(select(func.count(Pack.id)).where(
        Pack.discord_user_id == user_id, Pack.opened_at.is_(None)
    ))
    # Group copies before joining so duplicates never inflate set completion.
    owned = select(Copy.card_id).where(Copy.discord_user_id == user_id, user_instance_not_in_active_auction()).distinct().subquery()
    rows = await db.execute(
        select(Card.set_code, func.min(Card.set_name), func.count(Card.id), func.count(owned.c.card_id))
        .outerjoin(owned, Card.id == owned.c.card_id)
        .where(excluded_set_clause(Card.set_code))
        .group_by(Card.set_code)
    )
    sets = [{"code": code, "name": name, "total": total, "owned": have}
            for code, name, total, have in rows]
    sets.sort(key=lambda s: (s["owned"] == s["total"], -s["owned"] / s["total"], s["name"].casefold()))
    return dict(copies=copies, unique=unique, duplicates=copies - unique, favorites=favorites,
                graded=graded, unopened=unopened, sets=sets)
