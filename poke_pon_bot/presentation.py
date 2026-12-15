"""Shared Discord styling and links for player-facing surfaces."""
from __future__ import annotations

import discord

from poke_pon_bot.web.frontend_urls import site_origin

IRIS = 0xA193FF
LIME = 0xC0F36B
SKY = 0x64D8FF


def panel(*, color=IRIS, **kwargs) -> discord.Embed:
    return discord.Embed(color=color, **kwargs)


def shortcuts(settings, *items: tuple[str, str]) -> discord.ui.View:
    view = discord.ui.View(timeout=None)
    for label, path in items:
        view.add_item(discord.ui.Button(label=label, url=site_origin(settings) + path))
    return view
