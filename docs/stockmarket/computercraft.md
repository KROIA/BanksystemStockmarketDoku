---
title: "Market Interface"
description: "Read prices and trade from a CC: Tweaked computer with the Market Interface: list markets, place and cancel orders in Lua."
tags: ["ComputerCraft", "CC Tweaked", "Lua", "Market Interface"]
---

# Market Interface

The **Market Interface** connects a CC: Tweaked computer to the stock market. A Lua program on the computer can list the markets, read prices, place market and limit orders, list your open orders and cancel them.

New to computers? Read [Computers and Lua](../computercraft.md) first. It shows how to place a computer, write a program and find the block.

<figure markdown="span">
  ![A Market Interface with an advanced computer next to it and a 3x2 monitor above that shows the market prices](../assets/images/stockmarket/market-interface-setup.png){ width="600" }
</figure>

## Before you start

- **CC: Tweaked** must be installed. Without it, the block can't be crafted or used. CC: Tweaked has no release for Minecraft 1.21.2, 1.21.3, 1.21.5, 1.21.6, 1.21.9 and 1.21.10, so the mod for these versions doesn't contain the block at all.
- A server admin can switch the block off with the **ComputerCraft integration** setting of either mod. Then every call answers `nil, "disabled on this server"`.
- You need money or items in a [bank account](../banksystem/bank-accounts.md), like for [normal trading](trading.md).

## Recipe { #recipe }

<figure markdown="span">
  ![The Market Interface block](../assets/images/stockmarket/market-interface-block.png){ width="160" .own-size }
</figure>

A **Market Interface** is crafted from these items:

| | Left | Middle | Right |
|---|---|---|---|
| **Top** | Iron Nugget | Emerald | Iron Nugget |
| **Middle** | Circuit Board | Metal Case Block | Circuit Board |
| **Bottom** | Iron Nugget | Bank Transmitter Module | Iron Nugget |

The Circuit Board, the Metal Case Block and the Bank Transmitter Module come from BankSystem. See [BankSystem blocks and recipes](../banksystem/blocks-and-recipes.md).

<figure markdown="span">
  ![Crafting recipe: iron nuggets in the corners, an emerald on top, Circuit Boards beside a Metal Case Block, a Bank Transmitter Module below make a Market Interface](../assets/images/stockmarket/recipe-market-interface-block.png){ width="350" }
</figure>

## Whose accounts the computer uses

The player who places the block is its **owner**. Every order acts with the owner's accounts and rights, even while the owner is offline, and goes through the same checks as an order from the trading screen: account rights, frozen accounts, order size limit, trade cooldown, trading hours and locked funds.

- The computer can trade only with accounts where the owner has both **Allowed to deposit** and **Allowed to withdraw**, or with the owner's personal account. `accounts()` lists exactly those accounts.
- Another player who places the block becomes its owner. A block placed without a player has no owner and refuses every call.
- The block sees every market on the server. On a server linked to a master, orders go to the master like the orders of a player.

## Item names

Name a market by its item, in one of two forms: the item name, such as `"minecraft:diamond"`, or the bank item number `id` that `list()` shows. Use the number for variants with extra data, such as an enchanted book with a certain enchantment. If the name matches only such variants, the call answers `several items are named <name>, use a number from items("<name>")`: the Bank Interface's [`items`](../banksystem/computercraft.md#functions) finds the number. Money has no market.

## Functions

`peripheral.find("market_interface")` gives you a **market_interface** object. These are its methods, written like a declaration in C++ or Java: what each one returns, its name, and what it takes. Call them with a dot, for example `market.price("minecraft:diamond")`.

```cpp title="market_interface"
// Item: an item name such as "minecraft:diamond", or a bank item number (int).
// A refused call returns nil and an error text instead (see Messages).
class market_interface {
public:
    Account[] accounts();
    Market[]  list();
    double    price(Item item);
    bool      buy(int account, Item item, double amount);
    bool      sell(int account, Item item, double amount);
    long      limit(int account, Item item, double amount, double price);
    Order[]   orders(int account);
    bool      cancel(long orderID);
};

struct Account { int nr; string name; string type; };  // type: "personal", "company" or "shared"
struct Market  { int id; string item; string label; double price; bool open; };
struct Order   { long id; string item; string type; double amount; double filled; double price; };
```

Lua itself knows only numbers, strings, `true`/`false` and tables. The types tell you which of them a method wants:

- `int`, `long`, `double` are numbers. `int` and `long` are whole numbers, `double` may have decimals.
- `Market[]` is a Lua list, a table numbered from 1. Go through it with `ipairs`.
- `Market` and the other structs are tables with these fields, for example `market.list()[1].price`.

Prices and amounts are decimal numbers, in the units the game shows: an amount of `0.5` is half an item. Amounts and prices are rounded to two decimal places, so an amount below `0.005` is refused with `invalid amount`.

<div class="lua-api" markdown>

| Method | Example | What it does |
|---|---|---|
| `accounts()` | `local list = market.accounts()` | Lists the accounts the computer can trade with. `type` is `"personal"`, `"company"` or `"shared"`. |
| `list()` | `local markets = market.list()` | Lists every market. `id` is the bank item number, `item` the item name, `label` the name shown in the game, `price` the current price. `open` is `true` when the market accepts orders right now: it is within its trading hours and not paused by an admin (**Under Maintenance**). |
| `price(item)` | `local price = market.price("minecraft:diamond")` | Gives the current price of the market of `item`. |
| `buy(account, item, amount)` | `market.buy(12, "minecraft:diamond", 5)` | Buys `amount` of `item` for account number `account` with a market order. A market order buys right away at the best prices on offer. Gives `true` once the order is accepted. |
| `sell(account, item, amount)` | `market.sell(12, "minecraft:diamond", 5)` | Sells `amount` of `item` from account `account` with a market order. Gives `true` once the order is accepted. |
| `limit(account, item, amount, price)` | `local orderID = market.limit(12, "minecraft:diamond", 5, 150.5)` | Places a limit order for account `account`. A positive `amount` buys, a negative `amount` sells. It fills at `price` or better and waits in the order book until then. Gives the order's number. |
| `bookVolume(item, price [, endPrice])` | `local depth = market.bookVolume("minecraft:diamond", 90, 110)` | Gives the volume in the order book at `price`, or summed over the range from `price` to `endPrice` with both ends included, in either order. The result is always positive: buy and sell side are added. It is the same book as the order book screen, so it includes the generated (virtual) depth. Over a wide range the generated part is sampled, so the sum is approximate; player orders are exact. |
| `volume(item, startTime, endTime)` | `local vol, from, to = market.volume("minecraft:diamond", os.epoch("utc") - 86400000, os.epoch("utc"))` | Gives the traded volume between two times in milliseconds, like `os.epoch("utc")`, in either order. The range is widened to whole candles: the start rounds down, the end rounds up so its candle is included. Gives `volume, fromTime, toTime`, where `toTime` is the end (exclusive) of the last candle. A range over the server's candle limit (4096 by default) is refused. |
| `orders(account)` | `local open = market.orders(12)` | Lists the open limit orders of account `account`. `type` is `"buy"` or `"sell"`, `amount` the order's size, `filled` how much is done. |
| `cancel(orderID)` | `market.cancel(1042)` | Cancels one of the owner's open limit orders by its number. Gives `true` if it was cancelled. |

</div>

Amounts and prices must be greater than 0. `buy` and `sell` always take a positive amount.

For example, the volume traded in the last 24 hours, and the buy and sell volume within 5 % of the current price:

```lua
local item = "minecraft:diamond"
local now = os.epoch("utc")
local traded = market.volume(item, now - 24 * 3600 * 1000, now)

local price = market.price(item)
local depth = market.bookVolume(item, price * 0.95, price * 1.05)
print(traded, depth)
```

`true` from `buy` or `sell` means the order was accepted, not that it filled completely. A market order with too little volume on the other side fills only partly, like on the trading screen. Look at your bank account or `orders` to see the result.

### Messages

When a call is refused, you get `nil` and one of these texts:

| Text | What it means |
|---|---|
| `unknown item X` | No item has this name or number. |
| `no market for X` | The item exists but has no market, for example money. |
| `no access to account N` | The account doesn't exist, or the owner can't use it. Both look the same on purpose. |
| `no permission to deposit on account N` | The owner lacks **Allowed to deposit**. |
| `no permission to withdraw on account N` | The owner lacks **Allowed to withdraw**. |
| `account N is frozen` | An admin froze the account. |
| `not enough money` | A buy needs more money than the account holds free. |
| `not enough items` | A sell needs more items than the account holds free. |
| `market closed` | The market is outside its trading hours or under maintenance. |
| `order too large (max N)` | The market's order size limit is N items. |
| `trading too fast, retry in N ms` | The trade cooldown is still running. |
| `invalid amount`, `invalid price` | The market refused the number, for example because it is too small. |
| `invalid time` | `volume`: a time is negative or not a number. |
| `time range too long` | `volume`: the range covers more candles than the server returns in one answer (4096 by default). Ask for a shorter range. |
| `no open order N` | `cancel`: the owner has no open limit order with this number. |
| `trading paused until the server restarts (currency changed)` | An admin changed the currency. Trading resumes after a restart. |
| `no connection to the master server` | On a slave server, the link to the master is down. |
| `refused by the master server` | The master refused the order for a reason of its own. |
| `disabled on this server` | An admin switched the integration off. |
| `no owner` | The block was placed without a player. |
| `internal error` | Something unexpected happened. The server log has details. |

## Example scripts

Every script starts the same way and stops with a message if there is no block:

```lua
local market = peripheral.find("market_interface")
if not market then error("No Market Interface next to this computer", 0) end
```

Save each script with `edit <name>.lua` as shown in [Computers and Lua](../computercraft.md#write-and-run-a-program).

??? example "List the markets"

    ```lua title="markets.lua"
    local market = peripheral.find("market_interface")
    if not market then error("No Market Interface next to this computer", 0) end

    local rows, err = market.list()
    if not rows then error(err, 0) end

    for _, m in ipairs(rows) do
      print(m.id, m.label, m.price, m.open and "" or "(closed)")
    end
    ```

    ```text title="Output"
    > markets
    5 Iron Ingot 18.23
    9 Gold Ingot 42.17
    17 Diamond 159.62
    21 Emerald 101.07
    30 Wheat 2.03 (closed)
    ```

??? example "Read one price"

    Run it like this: `price minecraft:diamond`.

    ```lua title="price.lua"
    local market = peripheral.find("market_interface")
    if not market then error("No Market Interface next to this computer", 0) end

    local item = ({ ... })[1]
    if not item then error("Usage: price <item>", 0) end

    local price, err = market.price(item)
    if price then print(item .. ": " .. price) else print("Refused: " .. err) end
    ```

    ```text title="Output"
    > price minecraft:diamond
    minecraft:diamond: 159.62
    ```

??? example "Buy and sell"

    Find your account number first with `market.accounts()`. This script sells or buys at the market price. Run it like this: `trade buy 12 minecraft:diamond 5`.

    ```lua title="trade.lua"
    local market = peripheral.find("market_interface")
    if not market then error("No Market Interface next to this computer", 0) end

    local side, nr, item, amount = ...
    nr, amount = tonumber(nr), tonumber(amount)
    if not ((side == "buy" or side == "sell") and nr and item and amount) then
      error("Usage: trade <buy|sell> <account> <item> <amount>", 0)
    end

    local ok, err = market[side](nr, item, amount)
    if ok then print("Order accepted") else print("Refused: " .. err) end
    ```

    ```text title="Output"
    > trade buy 12 minecraft:diamond 5
    Order accepted
    ```

??? example "Place and cancel a limit order"

    Run `limit 12 minecraft:diamond 5 80` to buy 5 at 80 or less. Use a negative amount to sell. The script prints the order number. Cancel it with `cancel <number>`.

    ```lua title="limit.lua"
    local market = peripheral.find("market_interface")
    if not market then error("No Market Interface next to this computer", 0) end

    local nr, item, amount, price = ...
    nr, amount, price = tonumber(nr), tonumber(amount), tonumber(price)
    if not (nr and item and amount and price) then
      error("Usage: limit <account> <item> <amount> <price>", 0)
    end

    local id, err = market.limit(nr, item, amount, price)
    if id then print("Order " .. id .. " placed") else print("Refused: " .. err) end
    ```

    ```lua title="cancel.lua"
    local market = peripheral.find("market_interface")
    if not market then error("No Market Interface next to this computer", 0) end

    local id = tonumber(({ ... })[1])
    if not id then error("Usage: cancel <order number>", 0) end

    local ok, err = market.cancel(id)
    if ok then print("Cancelled") else print("Refused: " .. err) end
    ```

    ```text title="Output"
    > limit 12 minecraft:diamond 5 80
    Order 48213 placed
    > cancel 48213
    Cancelled
    ```

??? example "List your open orders"

    Run it with the account number: `myorders 12`.

    ```lua title="myorders.lua"
    local market = peripheral.find("market_interface")
    if not market then error("No Market Interface next to this computer", 0) end

    local nr = tonumber(({ ... })[1])
    if not nr then error("Usage: myorders <account number>", 0) end

    local rows, err = market.orders(nr)
    if not rows then error(err, 0) end

    for _, o in ipairs(rows) do
      print(o.id, o.type, o.item, o.filled .. "/" .. o.amount, "at " .. o.price)
    end
    ```

    ```text title="Output"
    > myorders 12
    48213 buy minecraft:diamond 0/5 at 80
    48220 sell minecraft:emerald 2/10 at 105.5
    ```

??? example "Price ticker on a monitor"

    Place a CC: Tweaked **Monitor** next to the computer. It shows up to ten markets and refreshes every 10 seconds. Stop it with **Ctrl+T**.

    ```lua title="ticker.lua"
    local market = peripheral.find("market_interface")
    local mon = peripheral.find("monitor")
    if not market then error("No Market Interface next to this computer", 0) end
    if not mon then error("No monitor next to this computer", 0) end

    mon.setTextScale(0.5)

    while true do
      local rows, err = market.list()
      mon.clear()
      mon.setCursorPos(1, 1)
      mon.write("Market prices")
      if not rows then
        mon.setCursorPos(1, 2)
        mon.write(err)
      else
        for i, m in ipairs(rows) do
          if i > 10 then break end
          mon.setCursorPos(1, i + 1)
          mon.write(m.label .. "  " .. m.price)
        end
      end
      sleep(10)
    end
    ```

    ```text title="On the monitor"
    Market prices
    Iron Ingot  18.23
    Copper Ingot  7.82
    Gold Ingot  42.17
    Diamond  159.62
    ```

## Market Display { #market-display }

The [Stock Market Display](display-block.md) is a wall screen with a live price chart. With CC: Tweaked it is also a peripheral: a computer can choose the market, move the chart and draw its own lines, marks and text on top of it. You find it with `peripheral.find("market_display")`. The recipe is on [Blocks and recipes](blocks-and-recipes.md).

Place the computer next to **any** block of a screen. The whole screen is one peripheral, however many blocks it has. A display has no owner: any computer next to it can control it. The ComputerCraft integration setting is checked on every call.

### Choosing what it shows

The functions do what a player does at the display: pick the market, pick a second item for an item/item chart, and zoom and move the chart. A script can do this even after the **Apply** button was used, which a player can't.

```cpp title="market_display"
// Item: an item name such as "minecraft:diamond", or a bank item number (int).
// A refused call returns nil and an error text instead (see Messages).
// The drawing functions (drawLine, drawLineSeries, drawRect, drawPoint, drawText, render,
// getCanvasSize, getId) are on the page "Display drawing".
class market_display {
public:
    MarketInfo getMarket();
    bool       setMarket(Item item);
    bool       setPair(Item item, Item pairItem);
    bool       clearPair();
    bool       setAutoScale(bool on);
    bool       setView(double candles, double back, double minPrice, double maxPrice, long timeframeMs = nil);
    ViewInfo   getView();
};

struct MarketInfo { string item; int id; string pairItem; int pairId; bool autoScale; };
struct ViewInfo   { double candles; double back; double minPrice; double maxPrice; long timeframeMs; bool autoScale; };
```

<div class="lua-api" markdown>

| Method | Example | What it does |
|---|---|---|
| `getMarket()` | `local info = display.getMarket()` | Gives a table with the shown market: `item` is the item name and `id` the bank item number. `pairItem` and `pairId` are the second item of an item/item chart. `autoScale` tells whether the price axis fits itself. `item`, `id`, `pairItem` and `pairId` are missing while there is nothing to show. |
| `setMarket(item)` | `display.setMarket("minecraft:diamond")` | Shows the market of `item`. This is the **I want** item of the Configure Display window. The second item stays. The chart goes back to its own view, so call `setView` afterwards. Gives `true`. |
| `setPair(item, pairItem)` | `display.setPair("minecraft:diamond", "minecraft:gold_ingot")` | Shows an item/item chart in one call: `item` is the **I want** item, `pairItem` the **I have** item of the Configure Display window. The chart shows the price of `item` in `pairItem`. Like `setMarket`, the chart goes back to its own view. Gives `true`. |
| `clearPair()` | `display.clearPair()` | Back to a normal price chart. Needs a market first. Gives `true`. |
| `setAutoScale(on)` | `display.setAutoScale(false)` | `true`: the price axis fits the visible candles. `false`: it stays where `setView` put it. Gives `true`. |
| `setView(candles, back, minPrice, maxPrice [, timeframeMs])` | `display.setView(60, 0, 80, 120, 60000)` | Shows `candles` candles, the newest of them `back` candles before the latest one, between the prices `minPrice` and `maxPrice`. `back = 0` ends at the latest candle. `timeframeMs` is the length of one candle in milliseconds, for example `60000` for one minute. Without it, the chart keeps its timeframe. A length the chart doesn't offer falls back to its first one. Gives `true`. |
| `getView()` | `local view = display.getView()` | Gives the view as a table with `candles`, `back`, `minPrice`, `maxPrice`, `timeframeMs` (when set) and `autoScale`. Gives nothing while no view was set: the chart fits itself then. |

</div>

Turn `setAutoScale` off before `setView`, if you want the price range to stay as you set it.

### Drawing

The drawing functions are the same on every display, so they have [their own page](../computercraft-drawing.md): lines, rectangles, points and text in pixels of the display, or on the chart in time and price. The chart space is what makes a display useful for trading scripts: a line at `y = 90` stays at the price 90 when the chart moves. Drawing obeys the two [limits](../computercraft-drawing.md#limits) of that page and the **ComputerCraft integration** setting of BankSystem. A moving average, for example, can be drawn on the chart with `drawLineSeries` in chart space: see the [example](../computercraft-drawing.md#example).

### Market Display messages { #market-display-messages }

Besides the messages of [Display drawing](../computercraft-drawing.md#messages), the functions answer:

| Text | What it means |
|---|---|
| `unknown item X` | No item has this name or number. |
| `no market for X` | The item exists but has no market, for example money. |
| `no market set` | `clearPair` before the display shows a market. |
| `pair item must differ from the market item` | `setPair` with the same item twice. |
| `candles must be at least 5` | `setView` with fewer than 5 candles. |
| `back must be 0 or more` | `setView` with a negative `back`. |
| `price range must be 0 <= minPrice < maxPrice` | `setView` with a price range the chart can't show. |
| `timeframe must be positive` | `setView` with a `timeframeMs` of 0 or less. |
| `disabled on this server` | An admin switched the integration off. |
| `internal error` | Something unexpected happened. The server log has details. |

??? example "Show a market and mark a price"

    Shows a market with the last 60 one-minute candles and draws a green line and a label at a price. Run it like this: `showmarket minecraft:diamond 100`. The trading bots below build on this.

    ```lua title="showmarket.lua"
    local display = peripheral.find("market_display")
    if not display then error("No Market Display next to this computer", 0) end

    local item, level = ...
    level = tonumber(level)
    if not (item and level) then error("Usage: showmarket <item> <price>", 0) end

    local ok, err = display.setMarket(item)
    if not ok then error(err, 0) end

    display.setAutoScale(false)
    display.setView(60, 0, level * 0.5, level * 1.5, 60000)

    while true do
      local now = os.epoch("utc")
      -- chart space: x = time in epoch ms, y = price
      display.drawLine(now - 60 * 60000, level, now + 10 * 60000, level, 0x55FF55, "chart")
      display.drawText(now - 60 * 60000, level, "level " .. level, 0x55FF55, "chart")
      display.render()
      sleep(10)
    end
    ```

??? example "Show an item/item chart"

    Shows the price of one item in another item, for example diamonds in emeralds, with the price axis fitting itself. Run it like this: `showpair minecraft:diamond minecraft:emerald`.

    ```lua title="showpair.lua"
    local display = peripheral.find("market_display")
    if not display then error("No Market Display next to this computer", 0) end

    local item, pairItem = ...
    if not (item and pairItem) then error("Usage: showpair <item> <pair item>", 0) end

    -- one call sets both items: "I want" = item, "I have" = pairItem
    local ok, err = display.setPair(item, pairItem)
    if not ok then error(err, 0) end
    display.setAutoScale(true)

    local m = display.getMarket()
    print("Showing " .. m.item .. " in " .. m.pairItem)
    ```

---

## Trading bots

These scripts run on their own and trade for you while the computer is on. Read the warning in each one before you start it.

??? example "A simple auto trader"

    This script checks one price every 10 seconds. When it holds nothing and the price is below `BUY_BELOW`, it buys `AMOUNT` items once. It holds them until the price is above `SELL_ABOVE`, sells them and starts over. It remembers in the computer's settings whether it holds items, so a restart doesn't make it buy twice. It uses your first tradeable account.

    It also needs a [Market Display](#market-display) next to the computer. The display shows the market's chart with the two prices as lines, a green triangle pointing up for each buy and a red one pointing down for each sell, and a box with the price and what the bot is doing. Run it like this: `displaytrader minecraft:diamond 90 110` (item, buy below, sell above).

    !!! warning "It trades with real money"
        The script spends the money and items of your account. Start with a small `AMOUNT` and a market you can afford to lose on. Stop it with **Ctrl+T**.

    ```lua title="displaytrader.lua"
    -- displaytrader: buys once below BUY_BELOW, holds, sells above SELL_ABOVE, and shows it on a Market Display.
    -- Needs a Market Interface and a Market Display next to this computer.
    -- Usage: displaytrader [item] [buyBelow] [sellAbove]

    local args = { ... }
    local ITEM = args[1] or "minecraft:diamond"
    local BUY_BELOW = tonumber(args[2]) or 90
    local SELL_ABOVE = tonumber(args[3]) or 110
    local AMOUNT = 1            -- items per trade
    local INTERVAL = 10         -- seconds between price checks
    local MAX_MARKS = 20        -- trade markers kept on the chart
    local CANDLES = 60          -- candles the chart shows
    local CANDLE_MS = 60000     -- one candle per minute

    local GREEN, RED, YELLOW, WHITE = 0x55FF55, 0xFF5555, 0xFFFF55, 0xFFFFFF
    local BOX_Y = 24                        -- status box top, below the chart's time buttons
    local SHADE = 0x80000000    -- half transparent black

    local market = peripheral.find("market_interface")
    if not market then error("No Market Interface next to this computer", 0) end
    local display = peripheral.find("market_display")
    if not display then error("No Market Display next to this computer", 0) end

    local accounts, err = market.accounts()
    if not accounts or not accounts[1] then error(err or "No account to trade with", 0) end
    local account = accounts[1].nr

    local ok, e = display.setMarket(ITEM)
    if not ok then error("setMarket: " .. tostring(e), 0) end

    -- Remember across restarts whether we hold the bought items, so a restart doesn't buy twice.
    settings.load()
    local holding = settings.get("trader.holding", false)
    local function setHolding(value)
      holding = value
      settings.set("trader.holding", value)
      settings.save()
    end

    local marks = {}            -- { t = epoch ms, price = n, buy = bool }
    local status = "starting"
    local low, high             -- price range the chart shows

    -- Keep both thresholds and the price on the chart, with some room around them.
    local function fitView(price)
      local margin = (SELL_ABOVE - BUY_BELOW) * 0.5
      local lo = math.max(0, math.min(BUY_BELOW, price or BUY_BELOW) - margin)
      local hi = math.max(SELL_ABOVE, price or SELL_ABOVE) + margin
      if lo ~= low or hi ~= high then
        low, high = lo, hi
        display.setAutoScale(false)
        display.setView(CANDLES, 0, low, high, CANDLE_MS)
      end
    end

    -- A triangle around (t, price) in chart space; up = buy, down = sell. sx, sy: chart units per pixel.
    local function triangle(t, price, up, color, sx, sy)
      local w, h = 4 * sx, 4 * sy
      local tipY, baseY = price + (up and h or -h), price - (up and h or -h)
      display.drawLine(t - w, baseY, t + w, baseY, color, "chart")
      display.drawLine(t - w, baseY, t, tipY, color, "chart")
      display.drawLine(t + w, baseY, t, tipY, color, "chart")
    end

    local function draw(price)
      local cw, ch = display.getCanvasSize()
      local view = display.getView()
      local candleMs = view and view.timeframeMs or CANDLE_MS
      local sx, sy = CANDLES * candleMs / cw, (high - low) / ch
      local now = os.epoch("utc")
      local from, to = now - CANDLES * candleMs, now + 10 * candleMs

      -- threshold lines across the chart (chart space: x = epoch ms, y = price)
      display.drawLine(from, BUY_BELOW, to, BUY_BELOW, GREEN, "chart")
      display.drawLine(from, SELL_ABOVE, to, SELL_ABOVE, RED, "chart")
      display.drawText(from, BUY_BELOW, "buy below " .. BUY_BELOW, GREEN, "chart")
      display.drawText(from, SELL_ABOVE, "sell above " .. SELL_ABOVE, RED, "chart")

      -- one triangle per trade, at its time and price
      for _, m in ipairs(marks) do
        triangle(m.t, m.price, m.buy, m.buy and GREEN or RED, sx, sy)
      end

      -- status box in the top left corner, below the time buttons (canvas space: pixels, origin top left)
      display.drawRect(2, BOX_Y, math.min(cw - 4, 150), 34, SHADE, true)
      display.drawRect(2, BOX_Y, math.min(cw - 4, 150), 34, WHITE, false)
      display.drawText(6, BOX_Y + 4, "Auto trader " .. ITEM, WHITE)
      display.drawText(6, BOX_Y + 14, "price " .. (price and string.format("%.2f", price) or "?"), YELLOW)
      display.drawText(6, BOX_Y + 24, status, holding and GREEN or WHITE)

      local rok, rerr = display.render()
      if not rok then print("render: " .. tostring(rerr)) end
    end

    local function mark(price, buy)
      table.insert(marks, { t = os.epoch("utc"), price = price, buy = buy })
      if #marks > MAX_MARKS then table.remove(marks, 1) end
    end

    print("Trading " .. ITEM .. " with account " .. account .. ". Ctrl+T stops.")
    while true do
      local price, perr = market.price(ITEM)
      if not price then
        status = "no price"
        print("Price: " .. tostring(perr))
      elseif not holding and price < BUY_BELOW then
        local bok, be = market.buy(account, ITEM, AMOUNT)
        if bok then setHolding(true); mark(price, true) end
        print("Price " .. price .. ": " .. (bok and "bought, now holding" or ("buy refused: " .. tostring(be))))
      elseif holding and price > SELL_ABOVE then
        local sok, se = market.sell(account, ITEM, AMOUNT)
        if sok then setHolding(false); mark(price, false) end
        print("Price " .. price .. ": " .. (sok and "sold" or ("sell refused: " .. tostring(se))))
      end
      if price then status = holding and ("holding " .. AMOUNT .. ", sell above " .. SELL_ABOVE) or ("waiting, buy below " .. BUY_BELOW) end
      fitView(price)
      draw(price)
      sleep(INTERVAL)
    end
    ```

    <figure markdown="span">
      ![Candlestick chart: the price swings between 75 and 130. The bot buys once each time the price falls below 90, holds, and sells once each time it rises above 110](../assets/images/stockmarket/trader-bot.gif){ width="800" .own-size }
      <figcaption>What the trader does on a made-up price curve: blue triangles are buys, orange triangles sells.</figcaption>
    </figure>

??? example "A grid trading bot"

    A grid bot spreads limit orders over a range of prices, the grid. This one has 9 levels, 5 apart, and starts with the grid centred on the market price. It places a buy order on every level below the current price. When a buy order fills, it places a sell order one level higher. When that sell order fills, it places the buy order again. So every round trip earns the step, 5 per item, as long as the price moves up and down inside the grid.

    Once per hour the bot moves the grid to the price, by whole steps, so it follows a trend. It cancels its buy orders and places them again on the new grid. Its sell orders stay where they are, so items it already bought are still sold with a profit, even when that sell order is now outside the grid.

    The bot checks its orders every 10 seconds. An order that is gone from `orders` counts as filled, so don't cancel the bot's orders by hand while it runs. **Ctrl+T** stops it, cancels its open orders and clears the display. The buy orders lock their money in the account until they fill, so the account needs enough for all of them.

    It also needs a [Market Display](#market-display) next to the computer. The display shows the grid as one line per level: green for an open buy order, red for an open sell order, grey for a level without an order. Each filled buy gets a green triangle pointing up, each filled sell a red one pointing down. A box shows the price, the open orders and what the round trips earned. Run it like this: `displaygrid minecraft:diamond 5 9` (item, step, number of levels).

    !!! warning "It trades with real money"
        Start with a small `AMOUNT` and pick a `STEP` that fits the price of your market.

    ```lua title="displaygrid.lua"
    -- displaygrid: adaptive grid trading bot that shows its grid and trades on a Market Display.
    -- The grid starts centred on the market price and follows the price once per hour, in whole steps.
    -- Needs a Market Interface and a Market Display next to this computer.
    -- Usage: displaygrid [item] [step] [levels]

    local args = { ... }
    local ITEM = args[1] or "minecraft:diamond"
    local STEP = tonumber(args[2]) or 5      -- distance between levels
    local LEVELS = tonumber(args[3]) or 9    -- price levels in the grid
    local AMOUNT = 1                         -- items per order
    local INTERVAL = 10                      -- seconds between order checks
    local SHIFT_EVERY = 3600                 -- seconds between grid moves
    local MAX_MARKS = 20                     -- fill markers kept on the chart
    local CANDLES = 60                       -- candles the chart shows
    local CANDLE_MS = 60000                  -- one candle per minute

    local GREEN, RED, GREY, YELLOW, WHITE = 0x55FF55, 0xFF5555, 0x80AAAAAA, 0xFFFF55, 0xFFFFFF
    local BOX_Y = 24                        -- status box top, below the chart's time buttons
    local SHADE = 0x80000000                 -- half transparent black

    local market = peripheral.find("market_interface")
    if not market then error("No Market Interface next to this computer", 0) end
    local display = peripheral.find("market_display")
    if not display then error("No Market Display next to this computer", 0) end

    local accounts, err = market.accounts()
    if not accounts or not accounts[1] then error(err or "No account to trade with", 0) end
    local account = accounts[1].nr

    local ok, e = display.setMarket(ITEM)
    if not ok then error("setMarket: " .. tostring(e), 0) end

    local LOW, HIGH                          -- lowest and highest level of the grid
    local open = {}     -- order number -> { side = "buy" or "sell", level = price }
    local marks = {}    -- { t = epoch ms, price = n, buy = bool }
    local trips = 0     -- finished buy + sell round trips

    -- Centre the grid on a price, on whole steps, and show it with one step of room.
    local function centre(price)
      local mid = math.floor(price / STEP + 0.5) * STEP
      LOW = math.max(STEP, mid - math.floor((LEVELS - 1) / 2) * STEP)
      HIGH = LOW + (LEVELS - 1) * STEP
      display.setAutoScale(false)
      display.setView(CANDLES, 0, math.max(0, LOW - STEP), HIGH + STEP, CANDLE_MS)
    end

    local function place(side, level)
      -- buys only inside the grid; a sell is always placed, so bought items are never stuck
      if side == "buy" and (level < LOW or level > HIGH) then return end
      local amount = side == "buy" and AMOUNT or -AMOUNT
      local id, pe = market.limit(account, ITEM, amount, level)
      if id then
        open[id] = { side = side, level = level }
        print("Placed " .. side .. " at " .. level)
      else
        print(side .. " at " .. level .. " refused: " .. tostring(pe))
      end
      sleep(1)  -- stay below the trade cooldown
    end

    -- A buy order on every level below the price that has no order yet and whose sell isn't waiting one level up.
    local function fillBuys(price)
      local taken = {}
      for _, o in pairs(open) do taken[o.side .. o.level] = true end
      for level = LOW, HIGH, STEP do
        if level < price and not taken["buy" .. level] and not taken["sell" .. level]
            and not taken["sell" .. (level + STEP)] then
          place("buy", level)
        end
      end
    end

    -- Move the grid by whole steps towards the price. Buy orders are cancelled and placed again
    -- on the new grid; sell orders stay, so items already bought are still sold with a profit.
    local function shift(price)
      local oldLow = LOW
      centre(price)
      if LOW == oldLow then return end
      print("Grid moved by " .. (LOW - oldLow) .. ", now " .. LOW .. " to " .. HIGH)
      for id, o in pairs(open) do
        if o.side == "buy" and market.cancel(id) then open[id] = nil end
      end
      fillBuys(price)
    end

    local function mark(price, buy)
      table.insert(marks, { t = os.epoch("utc"), price = price, buy = buy })
      if #marks > MAX_MARKS then table.remove(marks, 1) end
    end

    -- A triangle around (t, price) in chart space; up = buy, down = sell. sx, sy: chart units per pixel.
    local function triangle(t, price, up, color, sx, sy)
      local w, h = 4 * sx, 4 * sy
      local tipY, baseY = price + (up and h or -h), price - (up and h or -h)
      display.drawLine(t - w, baseY, t + w, baseY, color, "chart")
      display.drawLine(t - w, baseY, t, tipY, color, "chart")
      display.drawLine(t + w, baseY, t, tipY, color, "chart")
    end

    local function draw(price)
      local cw, ch = display.getCanvasSize()
      local view = display.getView()
      local candleMs = view and view.timeframeMs or CANDLE_MS
      local low, high = math.max(0, LOW - STEP), HIGH + STEP
      if view then low, high = view.minPrice, view.maxPrice end
      local sx, sy = CANDLES * candleMs / cw, (high - low) / ch
      local now = os.epoch("utc")
      local from, to = now - CANDLES * candleMs, now + 10 * candleMs

      -- one line per level: green = open buy order, red = open sell order, grey = no order.
      -- Sell orders left outside the grid by a move are drawn too.
      local side = {}
      local first, last = LOW, HIGH
      local buys, sells = 0, 0
      for _, o in pairs(open) do
        side[o.level] = o.side
        first, last = math.min(first, o.level), math.max(last, o.level)
        if o.side == "buy" then buys = buys + 1 else sells = sells + 1 end
      end
      for level = first, last, STEP do
        local c = side[level] == "buy" and GREEN or side[level] == "sell" and RED or GREY
        if c ~= GREY or (level >= LOW and level <= HIGH) then
          display.drawLine(from, level, to, level, c, "chart")
          display.drawText(from, level, tostring(level), c, "chart")
        end
      end

      -- one triangle per filled order, at its time and price
      for _, m in ipairs(marks) do
        triangle(m.t, m.price, m.buy, m.buy and GREEN or RED, sx, sy)
      end

      -- status box in the top left corner, below the time buttons (canvas space: pixels, origin top left)
      display.drawRect(2, BOX_Y, math.min(cw - 4, 150), 54, SHADE, true)
      display.drawRect(2, BOX_Y, math.min(cw - 4, 150), 54, WHITE, false)
      display.drawText(6, BOX_Y + 4, "Grid bot " .. ITEM, WHITE)
      display.drawText(6, BOX_Y + 14, "price " .. (price and string.format("%.2f", price) or "?"), YELLOW)
      display.drawText(6, BOX_Y + 24, "grid " .. LOW .. " to " .. HIGH .. ", step " .. STEP, WHITE)
      display.drawText(6, BOX_Y + 34, "open: " .. buys .. " buy, " .. sells .. " sell", WHITE)
      display.drawText(6, BOX_Y + 44, "round trips " .. trips .. ", earned " .. trips * STEP * AMOUNT, WHITE)

      local rok, rerr = display.render()
      if not rok then print("render: " .. tostring(rerr)) end
    end

    -- Start: centre the grid on the current price and place the buy orders below it.
    local price, perr = market.price(ITEM)
    if not price then error(perr, 0) end
    centre(price)
    print("Grid on " .. ITEM .. " from " .. LOW .. " to " .. HIGH .. ", step " .. STEP .. ". Ctrl+T stops.")
    fillBuys(price)
    draw(price)

    local function run()
      local nextShift = os.epoch("utc") + SHIFT_EVERY * 1000
      while true do
        sleep(INTERVAL)
        local rows, oe = market.orders(account)
        if not rows then
          print("Orders: " .. tostring(oe))
        else
          -- an order that is gone from the list has filled
          local still = {}
          for _, o in ipairs(rows) do still[o.id] = true end
          local done = {}
          for id in pairs(open) do
            if not still[id] then done[#done + 1] = id end
          end
          for _, id in ipairs(done) do
            local o = open[id]
            open[id] = nil
            if o.side == "buy" then
              print("Bought at " .. o.level)
              mark(o.level, true)
              place("sell", o.level + STEP)
            else
              print("Sold at " .. o.level)
              mark(o.level, false)
              trips = trips + 1
              place("buy", o.level - STEP)
            end
          end
        end
        local now = market.price(ITEM)
        if now and os.epoch("utc") >= nextShift then
          nextShift = os.epoch("utc") + SHIFT_EVERY * 1000
          shift(now)
        end
        draw(now)
      end
    end

    -- Ctrl+T stops the script: cancel our open orders and clear the drawing on the way out.
    local rok, re = pcall(run)
    for id in pairs(open) do market.cancel(id) end
    display.render()
    print("Stopped, open orders cancelled")
    if not rok and re ~= "Terminated" then error(re, 0) end
    ```

    <figure markdown="span">
      ![Candlestick chart: dashed lines show the bot's open buy and sell orders. Each time the price crosses a buy order it fills, and a sell order appears one level higher](../assets/images/stockmarket/grid-bot.gif){ width="800" .own-size }
      <figcaption>What the grid bot does on the same made-up price curve: dashed lines are its open orders, triangles the filled ones.</figcaption>
    </figure>

## If something goes wrong

| What you see | Why | What to do |
|---|---|---|
| `peripheral.find` returns `nil` | The block doesn't touch the computer, or the computer is off. | Place them side by side and right-click the computer. |
| `unknown item X` or `no market for X` | The item name is wrong or the item has no market. | Run `markets.lua` for the names and numbers. |
| `trading too fast, retry in N ms` | You placed orders faster than the trade cooldown allows. | Add `sleep(1)` between orders. |
| `not enough money` or `not enough items` | The account lacks funds, or they are locked by open orders. | Deposit more, or cancel an order. See [Trading basics](trading.md#where-the-money-and-items-come-from). |
| `no access to account N` | The account number is wrong, or you can't trade with it. | Use a number from `market.accounts()`. |

## Related pages

- [Computers and Lua](../computercraft.md): placing a computer and running your first program.
- [Trading basics](trading.md): market orders, limit orders and the messages of the trading screen.
- [Display drawing](../computercraft-drawing.md): the drawing functions of the Market Display and the Bank Display.
- [Stock Market Display](display-block.md): building a screen and setting it up by hand.
- [Bank Interface](../banksystem/computercraft.md): read balances and move items from a computer.
