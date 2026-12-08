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

The peripheral type is `market_interface`. Prices and amounts are decimal numbers, in the units the game shows: an amount of `0.5` is half an item. Amounts and prices are rounded to two decimal places, so an amount below `0.005` is refused with `invalid amount`.

| Function | Returns |
|---|---|
| `accounts()` | A list of `{ nr, name, type }`, one per account the computer can trade with. `type` is `"personal"`, `"company"` or `"shared"`. |
| `list()` | A list of `{ id, item, label, price, open }`, one per market. `id` is the bank item number, `item` the item name, `label` the name shown in the game, `price` the current price. `open` is `true` when the market accepts orders right now: it is within its trading hours and not paused by an admin (**Under Maintenance**). |
| `price(item)` | The current price of the item's market, as a number. |
| `buy(account, item, amount)` | `true` once the market order is accepted. A market order buys right away at the best prices on offer. |
| `sell(account, item, amount)` | `true` once the market order is accepted. |
| `limit(account, item, amount, price)` | The order's number. A positive `amount` buys, a negative `amount` sells. It fills at `price` or better and waits in the order book until then. |
| `orders(account)` | A list of the open limit orders of the account: `{ id, item, type, amount, filled, price }`. `type` is `"buy"` or `"sell"`, `amount` the order's size, `filled` how much is done. |
| `cancel(orderID)` | `true` if one of the owner's open limit orders with this number was cancelled. |

The account number is the first argument of `buy`, `sell`, `limit` and `orders`. Amounts and prices must be greater than 0. `buy` and `sell` always take a positive amount.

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

### List the markets

```lua title="markets.lua"
local market = peripheral.find("market_interface")
if not market then error("No Market Interface next to this computer", 0) end

local rows, err = market.list()
if not rows then error(err, 0) end

for _, m in ipairs(rows) do
  print(m.id, m.label, m.price, m.open and "" or "(closed)")
end
```

### Read one price

Run it like this: `price minecraft:diamond`.

```lua title="price.lua"
local market = peripheral.find("market_interface")
if not market then error("No Market Interface next to this computer", 0) end

local item = ({ ... })[1]
if not item then error("Usage: price <item>", 0) end

local price, err = market.price(item)
if price then print(item .. ": " .. price) else print("Refused: " .. err) end
```

### Buy and sell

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

### Place and cancel a limit order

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

### List your open orders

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

### Price ticker on a monitor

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

### A simple auto trader

This script checks one price every 30 seconds. It buys when the price is below `BUY_BELOW` and sells when it is above `SELL_ABOVE`. It uses your first tradeable account.

!!! warning "It trades with real money"
    The script spends the money and items of your account. Start with a small `AMOUNT` and a market you can afford to lose on. Stop it with **Ctrl+T**.

```lua title="trader.lua"
local ITEM = "minecraft:diamond"
local BUY_BELOW = 90
local SELL_ABOVE = 110
local AMOUNT = 1

local market = peripheral.find("market_interface")
if not market then error("No Market Interface next to this computer", 0) end

local accounts, err = market.accounts()
if not accounts or not accounts[1] then
  error(err or "No account to trade with", 0)
end
local account = accounts[1].nr
print("Trading " .. ITEM .. " with account " .. account)

while true do
  local price, perr = market.price(ITEM)
  if not price then
    print("Price: " .. perr)
  elseif price < BUY_BELOW then
    local ok, e = market.buy(account, ITEM, AMOUNT)
    print("Price " .. price .. ": " .. (ok and "bought" or ("buy refused: " .. e)))
  elseif price > SELL_ABOVE then
    local ok, e = market.sell(account, ITEM, AMOUNT)
    print("Price " .. price .. ": " .. (ok and "sold" or ("sell refused: " .. e)))
  else
    print("Price " .. price .. ": waiting")
  end
  sleep(30)
end
```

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
- [Bank Interface](../banksystem/computercraft.md): read balances and move items from a computer.
