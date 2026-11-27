---
title: "Web interface"
description: "StockMarket's read-only web page with price charts: turning it on, the port, and what it shows."
---

# Web interface

StockMarket can show its markets on a web page. Players open it in a browser and follow prices without joining the game. The page only shows; nobody can trade or change anything through it.

<figure markdown="span">
  ![The web interface with the market list, a candle chart of the diamond market and the order book depth](../assets/images/stockmarket/web-interface.png){ width="600" }
</figure>

## Turning it on

1. Open the StockMarket Mod Settings: `/stockmarket manage` → **Mod Settings**.
2. In **Integrations**, turn on **Web interface (read-only)**.
3. Set the **Port**, default `8090`.
4. Click **Apply**. The page starts at once, no restart needed.

The page is then at `http://<server address>:<port>/`, for example `http://play.example.com:8090/`. The server log shows `[StockMarket Web] serving on …` when it runs.

The port must be between 1024 and 65535. It can't be the game port, the [network](multi-server.md) port or a port that another program uses. The Mod Settings refuse such a port before saving.

!!! warning "Everyone who can reach the port can see the page"
    The page has no login. Only open the port in your firewall if everyone may see your markets. The page never shows player names, UUIDs, account numbers or order IDs.

## What the page shows

- **The market list** on the left, with a search box. Click a market to open it. The markets are grouped under headings by [item category](#market-categories), with company shares last. Within a category they follow the creative inventory order. While you search, categories without a match are hidden. Click a heading to fold it in or out. Names include enchantments and potion effects, for example *Enchanted Book (Sharpness V)*. If two markets still have the same name, each gets its market number after it, such as *#4*.
- **The price chart**, as **Candles** or as a **Line**, with time frames from 1 minute to 1 day. With **Candles: use in-game time** on, the time frames are in-game hours, days and weeks instead.
- **Pair**: the price of one item in another, as in [item for item](../stockmarket/pair-trading.md) trading. Choose **I have** and **I want**.
- **Order book depth**: how many items are offered around the current price.
- **Open player orders**: player orders grouped by price, without names.
- **Recent trades (24 h)**: time, buy or sell, amount and average price.

Prices and the order book update every 2 seconds, the trades every 5 seconds.

## Market categories

The mod puts every item market into one of 17 categories by itself, also markets of items from other mods. You don't set anything per market. By default the order is:

1. Ores and raw materials
2. Ingots, gems and nuggets
3. Materials
4. Storage blocks
5. Wood
6. Building blocks
7. Colored blocks
8. Natural blocks and plants
9. Farming and crops
10. Food
11. Potions
12. Enchantments
13. Tools
14. Weapons and armor
15. Functional blocks
16. Redstone
17. Other

An item goes into the first category that fits:

1. **What it is.** Enchanted books go to **Enchantments**, potions and tipped arrows to **Potions**, everything you can eat to **Food**.
2. **Ores.** Ores and raw ores such as raw iron go to **Ores and raw materials**, also other mods' ores with the common ore tag.
3. **Crafting materials.** String, leather, sticks, dyes and the like go to **Materials**, by the item tags that mods share.
4. **Wood.** Logs, planks and what is made of them go to **Wood**, wooden doors, buttons and pressure plates too.
5. **The Redstone tab.** What the creative inventory's Redstone Blocks tab lists goes to **Redstone**: redstone dust, torch and lamp, repeaters, comparators, buttons, stone and metal pressure plates, rails, pistons, hoppers, droppers, dispensers, observers, TNT, and slime and honey blocks. Items that the Functional Blocks tab lists too go to **Functional blocks** instead, such as chests, barrels, furnaces, lecterns, jukeboxes, note blocks and cauldrons. The redstone torch and lamp stay in **Redstone**. Minecarts go to **Tools**, next to the boats.
6. **The other shared item tags.** For example, another mod's ingot with the common ingot tag goes to **Ingots, gems and nuggets**.
7. **Its creative inventory tab,** such as Building Blocks or Combat. Items of the Functional Blocks tab go to **Functional blocks**, items of the Ingredients tab to **Materials**.
8. **Otherwise Other.** This includes music discs and items that are only in a mod's own creative tab.

Company shares always come last, under their own heading.

Players can fold the categories on the page:

- Click a heading to fold or open just that category.
- The **Collapse all** button under the search box folds every category at once, also those the search hides. When all shown categories are folded, it reads **Expand all** and opens them all again.
- Typing in the search box opens every category with a matching market. Clearing the search doesn't fold them again, and the page's regular updates never open a folded category.
- The page only remembers which categories are folded while it is open. After a reload, all categories are open again.

To change the order, open the Mod Settings and go to **Integrations** → **Web interface (read-only)**. Under **Category order** (`WEB_INTERFACE_CATEGORY_ORDER`), ▲/▼ move a category up or down. Click **Apply**. An open page shows the new order within a few seconds, no restart needed. When an update adds categories, a saved order keeps your order and gets the new categories at their default position. See [Mod Settings](stockmarket/mod-settings.md#integrations).

## Item icons

The page shows each item's icon. Vanilla items need the Minecraft textures, and a dedicated server doesn't have them. An item without an icon shows a coloured badge with its initials instead.

**Download item textures** (`WEB_INTERFACE_DOWNLOAD_TEXTURES`) in **Integrations** fixes this. It is on by default. While the web interface is on, a dedicated master server downloads the Minecraft client of its version once from Mojang, about 27 MB for 1.21.1. It stores the file in `config/StockMarket/web/`, checks it against Mojang's published checksum and only reads the item textures from it. The setting takes effect without a restart.

- Singleplayer and LAN games never download anything. They use the game's own textures.
- If the download fails, for example because the server can't reach Mojang, the log shows *item texture download failed*. The server tries again at the next start or the next change in the Mod Settings.

If your server shouldn't download anything, turn the setting off. Then copy a Minecraft client jar or a resource pack with the item textures into `config/StockMarket/web/` yourself. In the official launcher, the client jar is `.minecraft/versions/<version>/<version>.jar`. The web interface reads this folder when it starts, so restart the server or turn the web interface off and on again.

## Where it runs

| Server | Web interface |
|---|---|
| A single server | On all network addresses, so other computers can reach it. |
| Master of a network | The same. It shows all markets of the network. |
| Slave | Never. Players use the master's page. |
| Singleplayer | Only on your own computer, at `http://127.0.0.1:<port>/`. |

## If the page doesn't open

| Problem | Fix |
|---|---|
| The log says *could not bind port* | Another program uses the port. Choose another one. |
| It works on the server machine but not from outside | Open the port in the firewall, or forward it on your router. Some hosting providers only allow ports they assign to you. |
| Nothing in the log | The setting is off, or this server is a slave. |

## Related pages

- [Features you can turn on and off](features.md): every switch of both mods.
- [Placeholders](placeholders.md): live prices in game.
- [Master and slave servers](multi-server.md): which server does what.
