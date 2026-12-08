---
title: Blocks and recipes
description: The Stock Market Block, the Trading Software, the Stock Market Display and the Newspaper, with their crafting recipes.
tags: ["Crafting", "Recipes", "Blocks", "Items"]
---

# Blocks and recipes

StockMarket adds three blocks and two items. Some recipes use parts from BankSystem: the **Terminal Block**, the **Empty Software** and the **Display**. You find their recipes on the [BankSystem recipe page](../banksystem/blocks-and-recipes.md).

| Block or item | What it does |
|---|---|
| **Stock Market Block** | Opens the trading screen. |
| **Trading Software** | Turns a Terminal Block into a Stock Market Block. |
| **Stock Market Display** | Shows a live price chart on a wall. |
| **Newspaper** | Opens the market news. |
| **Market Interface** | Lets a CC: Tweaked computer read prices and trade. Needs CC: Tweaked. See [below](#market-interface). |

## Stock Market Block

<figure markdown="span">
  ![The Stock Market Block](../assets/images/stockmarket/stockMarketTerminalBlock.png){ width="100" }
</figure>

Right-click it to open the trading screen. See [Trading basics](trading.md).

You don't craft this block directly:

1. Place a BankSystem **Terminal Block**.
2. Hold a **Trading Software** and right-click the Terminal Block.

The Terminal Block turns into a Stock Market Block. The software is not used up. When you break the block, it drops as a Stock Market Block, so you can place it somewhere else.

## Trading Software

One **Empty Software** and one **Emerald**, side by side.

<figure markdown="span">
  ![Crafting recipe: Empty Software and an emerald side by side make Trading Software](../assets/images/stockmarket/recipe_trading_software.png){ width="350" }
</figure>

## Stock Market Display

Four **Iron Nuggets** in the corners, three **Glass Panes** at the top, left and right, a BankSystem **Display** in the middle and an **Emerald** at the bottom.

<figure markdown="span">
  ![Crafting recipe: iron nuggets in the corners, glass panes on three sides, a Display in the middle and an emerald below make a Stock Market Display](../assets/images/stockmarket/recipe-stockmarket-display.png){ width="350" }
</figure>

How to build a screen from several displays: [Stock Market Display](display-block.md).

## Newspaper

One **Paper** and one **Ink Sac**, anywhere in the crafting grid. You only need one: the Newspaper is never used up.

<figure markdown="span">
  ![Crafting recipe: paper and an ink sac make a Newspaper](../assets/images/stockmarket/recipe-newspaper.png){ width="350" }
</figure>

How to read it: [Market news](newspaper.md).

## Market Interface

<figure markdown="span">
  ![The Market Interface block](../assets/images/stockmarket/market-interface-block.png){ width="100" }
</figure>

Connects a CC: Tweaked computer to the markets: a Lua program can read prices and place orders. Needs CC: Tweaked.

Iron Nuggets in the corners, an **Emerald** at the top, two BankSystem **Circuit Boards** left and right of a **Metal Case Block**, and a **Bank Transmitter Module** at the bottom.

<figure markdown="span">
  ![Crafting recipe: iron nuggets in the corners, an emerald on top, Circuit Boards beside a Metal Case Block, a Bank Transmitter Module below make a Market Interface](../assets/images/stockmarket/recipe-market-interface-block.png){ width="350" }
</figure>

How to use it: [Market Interface](computercraft.md).

## Related pages

- [BankSystem blocks and recipes](../banksystem/blocks-and-recipes.md): the Terminal Block, Empty Software and Display.
- [Getting started](../getting-started.md): building your first Bank Terminal and Stock Market Block.
- [How the two mods work together](../together.md): the Terminal Block family.
