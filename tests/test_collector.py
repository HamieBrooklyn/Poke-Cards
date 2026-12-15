"""Contract checks shared by the set tracker, Discord /play and catalog."""
from types import SimpleNamespace

import pytest
import pytest_asyncio
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from poke_pon_bot.cogs.general import TOPICS, Guide, topic_embed
from poke_pon_bot.db.base import Base
from poke_pon_bot.models.card import Card
from poke_pon_bot.models.auction import CardAuction
from poke_pon_bot.models.card_wishlist import UserCardWishlist
from poke_pon_bot.models.wishlist import UserWishlist
from poke_pon_bot.models.card_series import CardSeries
from poke_pon_bot.models.inventory import UserCardInstance
from poke_pon_bot.models.pack_instance import UserPackInstance
from poke_pon_bot.models.rarity import RarityClass
from poke_pon_bot.web.catalog_api import register_catalog_public_api
from poke_pon_bot.web.collection_api import register_collection_api
from poke_pon_bot.web.deck_api import register_deck_api
from poke_pon_bot.web.sessions import encode_session


def auth(uid):
    token = encode_session("test", user_id=uid, username="fixture", global_name=None, avatar_url=None)
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def api():
    engine = create_async_engine("sqlite+aiosqlite://")
    factory = async_sessionmaker(engine)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with factory() as db:
        db.add(RarityClass(id=1, code="common", display_name="Common"))
        for i, code in enumerate(("a", "a", "aa", "mcd1"), 1):
            db.add(Card(id=i, name=f"Card {i}", supertype="Pokémon", hp="80", set_code=code, set_name=code.upper(),
                        collector_number=str(i), tcg_card_id=str(i), image_small_url="",
                        image_large_url="", rarity_class_id=1))
        for i, (user, card) in enumerate(((1, 1), (1, 1), (2, 2))):
            db.add(UserCardInstance(public_id=f"DemoPublicCode0{i}", discord_user_id=user, card_id=card,
                                    is_favorite=i == 0, grade=7 if i == 0 else None))
        db.add(CardSeries(id=1, code="a", display_name="Series"))
        db.add(UserPackInstance(public_id="pack", discord_user_id=1, series_id=1))
        await db.commit()
    app = web.Application()
    settings = SimpleNamespace(web_session_secret="test", web_session_ttl_seconds=900, web_allowed_origins=("https://test.invalid",))
    bot = SimpleNamespace(async_session_factory=factory, settings=settings)
    register_catalog_public_api(app, bot=bot)
    register_collection_api(app, bot=bot, settings=settings)
    register_deck_api(app, bot=bot, settings=settings)
    async with TestClient(TestServer(app)) as client:
        yield client
    await engine.dispose()


@pytest.mark.asyncio
async def test_progress(api):
    assert (await api.get("/api/me/collector")).status == 401
    result = await api.get("/api/me/collector", headers=auth(1))
    assert "no-store" in result.headers["Cache-Control"]
    assert await result.json() == dict(copies=2, unique=1, duplicates=1, favorites=1, graded=1,
        unopened=1, sets=[dict(code="a", name="A", owned=1, total=2), dict(code="aa", name="AA", owned=0, total=1)])
    other = await (await api.get("/api/me/collector", headers=auth(3))).json()
    assert other["unique"] == other["unopened"] == 0


@pytest.mark.asyncio
@pytest.mark.parametrize("uid,mode,ids", [(1,"owned",[1]), (1,"duplicates",[1]), (2,"duplicates",[]),
                                          (1,"missing",[2]), (2,"missing",[1])])
async def test_catalog(api, uid, mode, ids):
    path = "/api/catalog?set_code=a&exact_set=1&rarity_tier=common&sort=rarity&ownership=" + mode
    assert (await api.get(path)).status == 401
    data = await (await api.get(path, headers=auth(uid))).json()
    assert data["total"] == len(ids)
    assert [row["id"] for row in data["items"]] == ids


@pytest.mark.asyncio
async def test_guide():
    for topic in TOPICS:
        embed = topic_embed(topic)
        assert len(embed) < 6000 and all(len(f.value) <= 1024 for f in embed.fields)
        view = Guide(SimpleNamespace(settings=SimpleNamespace()), 12, topic)
        assert len(view.children) <= 5
        view.stop()


@pytest.mark.asyncio
async def test_wishlist_roundtrip(api):
    headers = {**auth(1), "Origin": "https://test.invalid"}
    url = "/api/me/wishlist/2"
    assert (await api.put(url, headers=auth(1), json={"wishlisted": True})).status == 403
    assert (await api.put(url, headers=headers, json={"wishlisted": "no"})).status == 400
    for target in [True, True, False, False]:
        assert (await api.put(url, headers=headers, json={"wishlisted": target})).status == 200
        for viewer in [1, 2]:
            detail = await (await api.get("/api/catalog/cards/2", headers=auth(viewer))).json()
            assert detail["wishlisted"] is (target and viewer == 1)
            catalog = await (await api.get("/api/catalog?ownership=wishlist", headers=auth(viewer))).json()
            assert catalog["total"] == int(target and viewer == 1)


def test_return_to():
    from poke_pon_bot.web.oauth import _normalize_return_to
    site = "https://example.test"
    good = site + "/pokedex/?set=abc&ownership=missing"
    assert _normalize_return_to(good, "/", (site,)) == good
    assert _normalize_return_to("https://unrelated.test/", "/", (site,)) == "/"


@pytest.mark.asyncio
async def test_catalog_to_binder_to_combat_deck(api):
    detail = await (await api.get("/api/catalog/cards/1", headers=auth(1))).json()
    pid = detail["owned_copies"][0]["public_id"]
    result = await api.get("/api/me/collection", params={"q": pid}, headers=auth(1))
    body = await result.json()
    assert body["total"] == 1
    assert body["items"][0]["public_id"] == pid
    saved = await api.put("/api/me/deck", headers=auth(1), json={"public_ids": [pid]})
    assert saved.status == 200
    assert (await saved.json())["slots"][0]["public_id"] == pid
    other = await api.put("/api/me/deck", headers=auth(2), json={"public_ids": [pid]})
    assert other.status == 422
