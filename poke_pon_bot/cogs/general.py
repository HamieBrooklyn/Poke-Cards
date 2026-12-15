"""The same play, collect and exchange destinations as the web app."""
from __future__ import annotations

from urllib.parse import quote

import discord
from discord import app_commands
from discord.ext import commands
from sqlalchemy.exc import SQLAlchemyError

from poke_pon_bot.presentation import LIME, panel, shortcuts
from poke_pon_bot.services.collector import collector_summary
from poke_pon_bot.web.frontend_urls import site_origin


# Keep the longer reference available from the topic picker.
def reference():
    e = panel()
    e.add_field(
        name="`cd` — card drop",
        value="Open a pack and keep **one** of the revealed cards. Slash **`private`** hides the pack from the channel. "
        "Optional **half cooldown** durable SKU: **`/drop_boost`**.",
        inline=False,
    )
    e.add_field(
        name="`cs` — catalog / collection **search** (text list)",
        value="**`scope`**: `g` = the global imported catalog; `c` = cards *you* saved from drops. "
        "Add filters (name, rarity, Pokédex #, set fields for `g`, `card_ref` for an exact id, etc.).",
        inline=False,
    )
    e.add_field(
        name="`cv` — **card view** (large image)",
        value="**`scope`**: `g` to browse art and stats from the catalog (◀▶ in the first 100 matches), "
        "`c` to inspect a copy in your collection.",
        inline=False,
    )
    e.add_field(
        name="`colv` — **collection view** (flip through your cards)",
        value="Browse your saved cards newest-first with **◀** **▶** (optional **`limit`**). "
        "Same card details as **`cv c`**.",
        inline=False,
    )
    e.add_field(
        name="`coll` — **collection list**",
        value="Plain **text**, one line per card (Card ID in `` ` ``). **◀** **▶** pages.",
        inline=False,
    )
    e.add_field(
        name="`cevolve` — **card evolve**",
        value="Shows a **preview** (your printing → evolution target, with **cost**), then **Evolve** or **Cancel**. "
        "Pass your **Card ID** (same id as **`cv c`** / **`colv`**).",
        inline=False,
    )
    e.add_field(
        name="`packd` / `packv` / `packcolv` / `packcat` — **booster packs**",
        value=(
            "**`/packd`** — drop a random pack: **5,000** ₽, **10** 💎, or the consumable SKU.\n"
            "**`/packv`** — search a specific series, flip pack visuals, and buy with **💎**.\n"
            "**`/packcolv`** — flip through your **unopened** packs; **Open** rolls **10 + 1** card and grants 💎 from the code card.\n"
            "**`/packcat`** — browse the catalog with **`sort:`** `popular` / `rarest` / cost, and **`scope:`** `server` / `global`."
        ),
        inline=False,
    )
    e.add_field(
        name="`duel` / `deck` — **PvP & PvE duels**",
        value="**`/deck edit`** — interactive bench (**1–6** Pokémon): slot dropdown, reply with **Card ID**, clear/remove. **`/deck view`** — your bench.\n"
        "**`/duel challenge`** — challenge someone, optional **bet**; both **Accept** / **Ready**; decks stay hidden until the fight. "
        "Turn-based: damage uses each attack’s **energy cost** as its type vs the defender’s **card types** (main-series matchups: **green** = super effective, **red** = not very effective / no effect, **grey** = neutral in the battle log). "
        "Winner takes the **pot**.\n"
        "**`/pd`** / **`pppd`** — wild **Poke-duel** for ₽. Run the command again to spawn a new fight. "
        "Beat a rare (Illustration Rare+), high-HP (220+), or high-damage (170+) wild for a **💎 Crystal** bonus!",
        inline=False,
    )
    e.add_field(
        name="`trade` — **player trades**",
        value="**`/trade offer`** — you and another member list **Card IDs** (and optional **Pokedollars** on each side). "
        "They **Accept** or **Decline**; you can **Cancel offer**. **`/trade gift`** — give cards/₽ for nothing back. "
        "Chat: type **`trade`** for the same flow.",
        inline=False,
    )
    e.add_field(
        name="`auction` — **timed auctions**",
        value="**`/auction create`** — list a card (modal: **Card ID**, starting bid, **duration**). "
        "**`/auction search`** — optional **`seller`** (their listings only) plus name / rarity / Pokédex; in chat you can **reply** to someone instead of **`seller`**. "
        "**`/auction spotlight`** — feature **your active listing** in search for 24h (**12** 💎). "
        "**`/auction bid`** · chat: **`auction create`**, **`auction search`**, **`auction bid`**, **`auction spotlight`**.\n"
        "**`/auction bid`** / chat **`auction bid`** — listing **#** or **Card ID** + ₽. "
        "When time ends, highest bidder gets the card; seller receives the winning ₽.",
        inline=False,
    )
    e.add_field(
        name="**Crystal spends** (optional)",
        value=(
            "**`/cd`** — after opening a pack, tap **Reroll 8 💎** (right of the Take buttons) to replace one random unclaimed card.\n"
            "**`/auction spotlight`** — feature **your active listing** in search for **24h** (**12** 💎).\n"
            "**Website → Profile → Cosmetics** — preview, unlock, and **select** a **leaderboard avatar frame** (metals, gems, animated effects)."
        ),
        inline=False,
    )
    e.add_field(
        name="`marketcolv` — **card investing**",
        value="**`/marketcolv`** / **`ppmarketcolv`** — flip **your collection** with live **TCGPlayer** chart; pass a **Card ID** (`ppmarketcolv <id>`) to jump to that copy. **Buy** opens a ₽ amount prompt, **Sell** closes the position. "
        "**`/marketinveststatus`** / **`ppmis`** — list open investments. "
        "You can only invest in printings you own. Same panel is on the website collection card → **Market** tab.",
        inline=False,
    )
    e.add_field(
        name="`grade` — **PSA-style grading**",
        value="**`/grade`** — slab view for a copy in your collection; **roll** or **reroll** for **15** 💎. "
        "High grades (**7+**) can **bump display rarity** (never drops). Each roll also grants a random **enchantment film** (rarer films are harder to hit). "
        "High grades (**7+**) add a small **shop sell bonus**. Slab badges show on trades, auctions, and leaderboards.",
        inline=False,
    )
    e.add_field(
        name="`leaderboard` — **rankings**",
        value="**`/leaderboard`** — **global** or **server** rankings (strongest, tankiest, rarest, auctions, graded). "
        "Server-only: **packs opened**, **top traders**, **top collectors**. "
        "**`/servermilestones`** — community pack progress + admin config. "
        "Chat: **`ppleaderboard`** or **`lb`**.",
        inline=False,
    )
    e.add_field(
        name="`referral` — **invite friends**",
        value="**`/referral`** — your personal invite link, friends you invited, and your progress if someone referred you. "
        "First **`/cd`** after a first-time join rewards **both** of you; **25** 💎 more for the inviter at **10** packs (up to **3** friends).",
        inline=False,
    )
    e.add_field(
        name="`wishlist` — **card wishlist**",
        value="⭐ on **`/colv`** or **`/cv`** to wishlist a card. "
        "When someone drops or opens a wishlisted card in your server, you get tagged.\n"
        "**`/wishlist`** — view your wishlist. **`/wishlistremove`** — remove by name. "
        "Chat: **`wl`** / **`wlr`**.",
        inline=False,
    )
    return e.fields


TOPICS = {
    "Start here": ((), (("Collection", "/collection/"), ("Missions", "/missions/"), ("Guide", "/#player-guide"))),
    "Collect": ((0, 1, 2, 3, 4, 5), (("Collection", "/collection/"), ("Pokédex", "/pokedex/"), ("Crafting", "/craft/"))),
    "Packs & upgrades": ((6, 12, 10), (("Packs", "/packs/"), ("Shop", "/shop/"), ("Profile", "/settings/"))),
    "Play": ((7, 13), (("Combat decks", "/deck/"), ("TCG Tabletop", "/tcg/"), ("Leaderboards", "/leaderboard/"))),
    "Exchange": ((8, 9, 11), (("Trades", "/trades/"), ("Auctions", "/auctions/"), ("Activity", "/activity/"))),
    "Community": ((14, 15), (("Profile", "/settings/"), ("Missions", "/missions/"))),
}


def topic_embed(topic: str) -> discord.Embed:
    embed = panel(title=f"Poké Pon  /  {topic}")
    if topic == "Start here":
        embed.description = (
            "**1  ·  Get a card**\nUse `/cd` and tap Take on the card you want.\n\n"
            "**2  ·  Grow your collection**\nClaim `/daily`, check `/missions` and open saved packs with `/packcolv`.\n\n"
            "**3  ·  Play**\nPick up to six cards in `/deck edit`, then try a wild battle with `/pd`. "
            "For a 60-card game with a friend, choose Play below."
        )
        embed.add_field(name="More shortcuts", value="`/tutorial` · `/balance` · `/vote` · `/play` · `/ping` · `/hello`")
    else:
        fields = reference()
        for index in TOPICS[topic][0]:
            field = fields[index]
            embed.add_field(name=field.name, value=field.value, inline=False)
        if topic == "Collect":
            embed.add_field(name="Build", value="`/craft` · Combine cards and items. Check `/setchase` for seasonal progress.")
        if topic == "Play":
            embed.add_field(name="TCG Tabletop", value="Open a two-player table on the web. Build a separate 60-card deck or join with a code.")
    embed.set_footer(text="Choose a slash command in Discord or type ppcd, ppbal or pphelp in chat where enabled.")
    return embed


class Guide(discord.ui.View):
    def __init__(self, bot, owner: int, topic: str = "Start here"):
        super().__init__(timeout=600)
        self.bot = bot
        self.owner = owner
        self.topics.options = [discord.SelectOption(label=t, default=t == topic) for t in TOPICS]
        for label, path in TOPICS[topic][1]:
            self.add_item(discord.ui.Button(label=label, url=site_origin(bot.settings) + path, row=1))

    @discord.ui.select(placeholder="Choose a topic", row=0)
    async def topics(self, interaction: discord.Interaction, select: discord.ui.Select) -> None:
        topic = select.values[0]
        view = Guide(self.bot, interaction.user.id, topic)
        if self.owner != interaction.user.id:
            await interaction.response.send_message(embed=topic_embed(topic), view=view, ephemeral=True)
            return
        await interaction.response.edit_message(embed=topic_embed(topic), view=view)
        self.stop()


async def send_progress(bot, interaction: discord.Interaction) -> None:
    await interaction.response.defer(ephemeral=True, thinking=True)
    try:
        async with bot.async_session_factory() as db:
            data = await collector_summary(db, interaction.user.id)
    except SQLAlchemyError:
        await interaction.followup.send("Your collection is unavailable right now. Try /play again shortly.", ephemeral=True)
        return
    embed = panel(title="Your collection", color=LIME)
    embed.description = (
        f"**{data['copies']:,}** cards  ·  **{data['unique']:,}** unique  ·  **{data['duplicates']:,}** extras\n"
        f"**{data['favorites']:,}** favorites  ·  **{data['graded']:,}** graded  ·  **{data['unopened']:,}** unopened packs"
    )
    targets = [s for s in data["sets"] if 0 < s["owned"] < s["total"]][:3]
    links = [("Collection", "/collection/"), ("All sets", "/sets/")]
    if targets:
        embed.add_field(name="Closest to completion", inline=False, value="\n".join(
            f"**{s['name']}**  ·  {s['owned']}/{s['total']}  ·  {s['total'] - s['owned']} missing"
            for s in targets
        ))
        links.append(("Find missing cards", "/pokedex/?ownership=missing&set=" + quote(targets[0]["code"], safe="")))
    embed.set_footer(text="Open your saved packs with /packcolv" if data["unopened"] else "Use /cd for a new drop")
    await interaction.followup.send(embed=embed, view=shortcuts(bot.settings, *links), ephemeral=True)


class General(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.hybrid_command(name="help", description="Browse commands by topic and jump to the matching web tools.")
    async def pokepon_help(self, ctx: commands.Context) -> None:
        await ctx.send(embed=topic_embed("Start here"), view=Guide(self.bot, ctx.author.id), ephemeral=bool(ctx.interaction))

    @app_commands.command(name="play", description="See your collection, unopened packs and closest sets privately.")
    async def play(self, interaction: discord.Interaction) -> None:
        await send_progress(self.bot, interaction)

    @app_commands.command(name="ping", description="Check bot latency")
    async def ping(self, interaction: discord.Interaction) -> None:
        ms = round(self.bot.latency * 1000)
        await interaction.response.send_message(f"Pong — **{ms}** ms", ephemeral=False)

    @app_commands.command(name="hello", description="Greet you")
    async def hello(self, interaction: discord.Interaction) -> None:
        await interaction.response.send_message(
            f"Hello, {interaction.user.mention}!",
            ephemeral=False,
        )


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(General(bot))
