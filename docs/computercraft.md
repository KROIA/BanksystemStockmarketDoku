---
title: "Computers and Lua"
description: "Your first Lua program with CC: Tweaked: place a computer, connect a Bank Interface or Market Interface, write a script and run it."
tags: ["ComputerCraft", "CC Tweaked", "Lua", "Computer", "Peripheral", "Scripts"]
---

# Computers and Lua

With the mod **CC: Tweaked** (ComputerCraft) you can build in-game computers and program them in Lua. BankSystem and StockMarket each add one block that connects a computer to the bank or the market: the [Bank Interface](banksystem/computercraft.md) and the [Market Interface](stockmarket/computercraft.md). This page gets you from nothing to a running program. The two block pages then list every function and give you scripts to copy.

## Before you start

- CC: Tweaked is installed on your server or in your game. The two interface blocks exist only with it.
- CC: Tweaked has no release for some Minecraft versions: 1.21.2, 1.21.3, 1.21.5, 1.21.6, 1.21.9 and 1.21.10. On those versions you can't use the interface blocks.
- You have a **Computer** from CC: Tweaked. Its recipe is in the recipe book, or in JEI if you have it. An **Advanced Computer** works the same and also shows colours.
- You have the interface block you want to use. Recipes: [Bank Interface](banksystem/computercraft.md#recipe) and [Market Interface](stockmarket/computercraft.md#recipe).

## Connect the block to a computer

1. Place the **Computer**.
2. Place the interface block so that it touches the computer on any side. You must place the block yourself: the player who places it is its **owner**, and the computer acts with the owner's bank accounts.
3. Right-click the computer to open its screen.

The computer sees the block as a **peripheral**. It does not need a cable. A computer that is not next to the block can reach it through a CC: Tweaked wired modem and cables. The peripheral then gets a name such as `bank_interface_0` instead of a side name.

## Write and run a program

CC: Tweaked comes with a small text editor. Use it to write a program that lists everything the computer sees.

1. On the computer's screen, type `edit peripherals.lua` and press Enter. The editor opens.
2. Type this program:

    ```lua
    for _, name in ipairs(peripheral.getNames()) do
      print(name, peripheral.getType(name))
    end
    ```

3. Press **Ctrl**. A menu appears at the bottom. Move to **Save** with the arrow keys and press Enter. Then press **Ctrl** again and choose **Exit**.
4. Type `peripherals` and press Enter. The program runs.

With an interface block on the left and a monitor on top, you see something like this:

```text
left    bank_interface
top     monitor
```

The second word is the **type**. The Bank Interface has the type `bank_interface`, the Market Interface has the type `market_interface`. If a block is missing from the list, it isn't touching the computer.

A program stays on the computer. You can run it again any time by typing its name, and change it with `edit peripherals.lua`. To stop a program that is still running, hold **Ctrl** and press **T**.

## Use the peripheral in a program

You get the block in a program in one of two ways:

```lua
local bank = peripheral.find("bank_interface")   -- finds it on any side
local same = peripheral.wrap("left")             -- the block on one side
```

`peripheral.find` returns `nil` if there is no such block. The block pages' scripts all start with a check for that.

To see which functions a block offers:

```lua
local bank = peripheral.find("bank_interface")
print(table.concat(peripheral.getMethods(peripheral.getName(bank)), " "))
```

Use `market_interface` instead for the Market Interface.

## What a call returns

Every function of both blocks follows the same two rules:

- **A call that works returns its value.** For example `bank.balance(3, "minecraft:diamond")` returns a number.
- **A call that is refused returns `nil` and a text.** You get two values: `local value, err = bank.balance(...)`. When `value` is `nil`, `err` says why, for example `no access to account 3`.

A call with an argument of the wrong kind, such as a text where a number belongs, stops the program with an error instead.

The refusal texts are listed with each block. Two of them can happen on every call:

| Text | What it means | What to do |
|---|---|---|
| `disabled on this server` | A server admin switched the **ComputerCraft integration** off. | Ask the admin. |
| `no owner` | The block was placed without a player, for example by a dispenser. | Break the block and place it by hand. |

## Handling errors in a script

A script that trades should check every call. This pattern works for all functions:

```lua
local ok, err = market.buy(account, "minecraft:diamond", 1)
if not ok then
  print("Refused: " .. err)
  return
end
```

`ok` is the returned value, so for functions that return a number you can use the same pattern with a better name.

## Calls and events

- **Every call takes at least one game tick.** The blocks' functions run on the server's main thread, so the computer waits for the next tick (1/20 second) before it gets the answer. A loop of 100 calls takes about 5 seconds. On a server linked to a master, the computer also waits for the master's answer.
- **While a call waits, other events are thrown away.** Key presses, redstone changes or timers that arrive during the call are lost for the code that made the call. To react to events while a script trades, run the two parts side by side with `parallel.waitForAny`. Each part then gets its own copy of every event:

    ```lua
    local function trade()
      while true do
        -- calls to the block here
        sleep(10)
      end
    end

    local function keys()
      while true do
        local _, key = os.pullEvent("key")
        if key == keys.q then return end   -- Q stops the script
      end
    end

    parallel.waitForAny(trade, keys)
    ```

- **The blocks send no events.** Nothing tells the computer that items arrived in a buffer or that an order filled. Ask the block in a loop with a `sleep` between the checks, as the example scripts do.

## Both blocks on one computer

One computer can use the Bank Interface and the Market Interface together. Place both blocks against the computer, or connect them with **Wired Modems** and **Networking Cable** from CC: Tweaked. Put a modem on the computer and one on each block, join them with cable, and right-click each block's modem: its ring turns red and the chat names the peripheral. `peripheral.find` then finds the blocks through the cable.

This script sells what a hopper brings in. A hopper fills the Bank Interface's input buffer with diamonds. Every 10 seconds the script deposits them, sells them on the market and shows the money on a monitor.

```lua title="seller.lua"
local ITEM = "minecraft:diamond"

local bank = peripheral.find("bank_interface")
local market = peripheral.find("market_interface")
local mon = peripheral.find("monitor")
if not bank then error("No Bank Interface found", 0) end
if not market then error("No Market Interface found", 0) end

-- An account both blocks can use: the market lists only accounts it can trade with.
local accounts, err = market.accounts()
if not accounts or not accounts[1] then error(err or "No account to trade with", 0) end
local account = accounts[1].nr
print("Selling " .. ITEM .. " from account " .. account .. ". Hold Ctrl+T to stop.")

while true do
  local got, derr = bank.deposit(account, ITEM)
  if not got then
    print("Deposit: " .. derr)
  elseif got > 0 then
    local ok, serr = market.sell(account, ITEM, got)
    print(ok and ("Sold " .. got) or ("Sell refused: " .. serr))
  end

  local money = bank.balance(account, "money")
  if mon and money then
    mon.clear()
    mon.setCursorPos(1, 1)
    mon.write("Money: " .. money)
  end
  sleep(10)
end
```

The market sells at the best prices on offer, so check the price first if it matters: see the auto trader on the [Market Interface](stockmarket/computercraft.md) page.

## Tips

- Use `sleep(10)` in loops. A loop without a pause makes the computer stop with *Too long without yielding*.
- `textutils.serialise(value)` turns a table into text, so `print(textutils.serialise(rows))` shows what a function returned. This is the quickest way to find out what is in a result.
- Press **Ctrl+T** to stop a program that waits or loops.

## Related pages

- [Bank Interface](banksystem/computercraft.md): read accounts, deposit, withdraw and transfer from a computer.
- [Market Interface](stockmarket/computercraft.md): read prices and place orders from a computer.
- [Bank accounts](banksystem/bank-accounts.md): the rights a computer needs on an account.
