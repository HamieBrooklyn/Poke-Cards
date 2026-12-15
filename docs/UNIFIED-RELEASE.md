# Poké Pon release map

The Discord process owns the aiohttp API, authenticated website sessions, real-time trade and tabletop connections, and the game database. The static website lives in the separate hamiebrooklyn.github.io repository. Both repositories use the branch rework/unified-experience for this release.

## Integration

- Discord /play and GET /api/me/collector use the same read-only summary. Counts include visible copies and distinct printings. Active listings are hidden until settlement. Extra copies count by printing. The existing collection Duplicates filter groups Pokémon by Pokédex number.
- GET /api/catalog supports ownership values all, owned, missing, duplicates and wishlist. Personal filters require a current session. Set links send exact_set=1 to distinguish similar set codes. Catalog filters run before pagination.
- GET /api/catalog/cards/{card_id} returns the wishlist state for a signed-in player. PUT /api/me/wishlist/{card_id} takes a boolean wishlisted in JSON and requires a configured frontend origin. The Discord star and website use the same printing IDs. Removal clears both current and legacy rows.
- Discord /help offers topic selection. /wishlist and /wishlistremove are now registered. /play replies privately. Combat decks and 60-card tabletop decks remain separate.
- Existing saves, drop probabilities, economy, billing, migrations, command names, chat aliases and WebSocket protocols are retained. The artwork and new controls do not change game rules.

## Verification and release

Run `python -m pytest -q` with requirements, pytest and pytest-asyncio installed. The website has a separate fixture-based browser test. The tests do not process live payments or issue real trades.

Check the live launchd working directory before updating. The older Mac workflow points to a different checkout. Keep staging changes and its database separate. Make a consistent SQLite online backup, verify it, and check for active play. Deploy the backend before the site. Fast-forward the running service checkout, restart only the production service and check the API and command sync. Publish the static site to the Pages source branch and check the public pages and assets.

For a code rollback, revert the website release first, then the backend release and restart production. The previous website revision is 8bc9093 and the previous backend revision is eee2965. This release adds no schema migrations. Restoring an old database would discard new player progress.

## Registered interfaces

The comparison loads every configured extension offline, including optional integrations. Slash groups are counted along with their subcommands. HTTP HEAD entries are excluded.

### Slash

73 retained, 3 added.

- `auction`
- `auction bid`
- `auction create`
- `auction search`
- `auction spotlight`
- `balance`
- `cd`
- `cevolve`
- `coll`
- `colv`
- `craft`
- `cs`
- `cv`
- `daily`
- `deck`
- `deck edit`
- `deck view`
- `dev`
- `dev catalog_news_seed`
- `dev catalog_news_sync`
- `dev drop`
- `dev drop_theme`
- `dev drop_theme clear`
- `dev drop_theme set`
- `dev drop_theme show`
- `dev event`
- `dev event add`
- `dev event cancel`
- `dev event list`
- `dev event template_weekend_luck`
- `dev grant_card`
- `dev grant_drop_boost_entitlement`
- `dev grant_pack`
- `dev list_skus`
- `dev luck_boost`
- `dev luck_boost clear`
- `dev luck_boost set`
- `dev luck_boost show`
- `dev pokedollars`
- `dev reset_referral`
- `dev reset_tutorial`
- `dev set_chase`
- `dev set_chase reset`
- `dev set_chase simulate`
- `dev set_chase status`
- `dev set_crystals`
- `dev sync_assemblies`
- `dev test_referral`
- `drop_boost`
- `duel`
- `duel challenge`
- `grade`
- `hello`
- `help`
- `leaderboard`
- `marketcolv`
- `marketinveststatus`
- `missions`
- `packcat`
- `packcolv`
- `packd`
- `packv`
- `pd`
- `ping`
- `play` (new)
- `referral`
- `servermilestones`
- `servermilestones config`
- `setchase`
- `trade`
- `trade gift`
- `trade offer`
- `tutorial`
- `vote`
- `wishlist` (new)
- `wishlistremove` (new)

### Chat

38 retained, 2 added.

- `auction`
- `auction bid`
- `auction create`
- `auction search`
- `auction spotlight`
- `balance`
- `cd`
- `cevolve`
- `coll`
- `colv`
- `craft`
- `cs`
- `cv`
- `daily`
- `deck`
- `deck edit`
- `deck view`
- `drop_boost`
- `duel`
- `duel challenge`
- `grade`
- `help`
- `leaderboard`
- `marketcolv`
- `marketinveststatus`
- `missions`
- `packcat`
- `packcolv`
- `packd`
- `packv`
- `pd`
- `servermilestones`
- `servermilestones config`
- `trade`
- `trade gift`
- `trade offer`
- `tutorial`
- `vote`
- `wishlist` (new)
- `wishlistremove` (new)

### Aliases

59 retained, 4 added.

- `ab`
- `abd`
- `ac`
- `ahs`
- `alc`
- `as`
- `asp`
- `c`
- `chal`
- `dc`
- `e`
- `find`
- `g`
- `guildmilestones`
- `lb`
- `o`
- `pcbal`
- `pcdaily`
- `pcleaderboard`
- `pcpd`
- `pcvote`
- `pcwishlist` (new)
- `pcwishlistremove` (new)
- `ppbal`
- `ppbalance`
- `ppcd`
- `ppcevolve`
- `ppcoll`
- `ppcolv`
- `ppcraft`
- `ppcs`
- `ppcv`
- `ppdaily`
- `ppday`
- `ppdb`
- `ppdboost`
- `ppdrop_boost`
- `ppev`
- `ppevol`
- `ppgr`
- `ppgrade`
- `ppkcol`
- `ppmarketcolv`
- `ppmarketinveststatus`
- `ppmis`
- `ppmissions`
- `pppackc`
- `pppackcat`
- `pppackcolv`
- `pppackd`
- `pppackv`
- `pppcat`
- `pppvd`
- `pptut`
- `pptutorial`
- `ppvote`
- `pvote`
- `serverstats`
- `tg`
- `to`
- `v`
- `wl` (new)
- `wlr` (new)

### Routes

83 retained, 2 added.

- `GET /api/auctions`
- `GET /api/auctions/{id}`
- `GET /api/catalog`
- `GET /api/catalog/cards/{card_id}`
- `GET /api/catalog/facets`
- `GET /api/crystal-sinks`
- `GET /api/events`
- `GET /api/guild-milestones`
- `GET /api/leaderboards`
- `GET /api/market/cards/{card_id}`
- `GET /api/me`
- `GET /api/me/activity`
- `GET /api/me/assembly/pieces`
- `GET /api/me/balances`
- `GET /api/me/cards/{public_id}`
- `GET /api/me/cards/{public_id}/slab`
- `GET /api/me/collection`
- `GET /api/me/collection/evolution-sections`
- `GET /api/me/collector` (new)
- `GET /api/me/deck`
- `GET /api/me/duel-user-search`
- `GET /api/me/duels`
- `GET /api/me/duels/{id}`
- `GET /api/me/guilds`
- `GET /api/me/market`
- `GET /api/me/market/cards/{card_id}`
- `GET /api/me/missions`
- `GET /api/me/notifications`
- `GET /api/me/notifications/summary`
- `GET /api/me/packs`
- `GET /api/me/referrals`
- `GET /api/me/settings`
- `GET /api/me/trade-user-search`
- `GET /api/me/trades`
- `GET /api/me/trades/pending-count`
- `GET /api/me/trades/{id}`
- `GET /api/news`
- `GET /api/news/{news_id}`
- `GET /api/packs/catalog`
- `GET /api/packs/catalog`
- `GET /api/packs/catalog/{code}`
- `GET /api/packs/catalog/{code}`
- `GET /api/packs/search`
- `GET /api/packs/search`
- `GET /auth/discord/callback`
- `GET /auth/discord/login`
- `GET /static/manual-cards`
- `GET /ws/duels/{id}`
- `GET /ws/trades/{id}`
- `PATCH /api/me/settings`
- `POST /api/auctions`
- `POST /api/auctions/{id}/bid`
- `POST /api/auctions/{id}/spotlight`
- `POST /api/me/assembly/assemble`
- `POST /api/me/assembly/quote`
- `POST /api/me/cards/bulk-sell`
- `POST /api/me/cards/bulk-sell/quote`
- `POST /api/me/cards/{public_id}/evolve`
- `POST /api/me/cards/{public_id}/favorite`
- `POST /api/me/cards/{public_id}/grade`
- `POST /api/me/cards/{public_id}/grade/remove`
- `POST /api/me/cards/{public_id}/sell`
- `POST /api/me/craft`
- `POST /api/me/craft/open-pack`
- `POST /api/me/duels`
- `POST /api/me/duels/{id}/accept`
- `POST /api/me/duels/{id}/cancel`
- `POST /api/me/duels/{id}/decline`
- `POST /api/me/duels/{id}/surrender`
- `POST /api/me/leaderboard-frame/unlock`
- `POST /api/me/market/buy`
- `POST /api/me/market/sell`
- `POST /api/me/missions/{id}/claim`
- `POST /api/me/notifications/read`
- `POST /api/me/set-chase/claim`
- `POST /api/me/trades`
- `POST /api/me/trades/{id}/accept`
- `POST /api/me/trades/{id}/cancel`
- `POST /api/me/trades/{id}/decline`
- `POST /api/me/trades/{id}/ready`
- `POST /api/me/trades/{id}/update`
- `POST /auth/logout`
- `POST /topgg/webhook`
- `PUT /api/me/deck`
- `PUT /api/me/wishlist/{card_id}` (new)
