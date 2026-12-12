---
title: "Bank Interface"
description: "Use your bank accounts from a CC: Tweaked computer with the Bank Interface: read balances, deposit, withdraw and transfer in Lua."
tags: ["ComputerCraft", "CC Tweaked", "Lua", "Bank Interface"]
---

# Bank Interface

The **Bank Interface** connects a CC: Tweaked computer to your bank accounts. A Lua program on the computer can list your accounts, read balances, deposit and withdraw items and transfer items or money between accounts.

New to computers? Read [Computers and Lua](../computercraft.md) first. It shows how to place a computer, write a program and find the block.

<figure markdown="span">
  ![A chest feeds a hopper into the Bank Interface, a second hopper below it fills a chest, an advanced computer stands next to it](../assets/images/banksystem/bank-interface-setup.png){ width="600" }
</figure>

## Before you start

- **CC: Tweaked** must be installed. Without it, the block can't be crafted or used. CC: Tweaked has no release for Minecraft 1.21.2, 1.21.3, 1.21.5, 1.21.6, 1.21.9 and 1.21.10, so the mod for these versions doesn't contain the block at all.
- A server admin can switch the block off with the **ComputerCraft integration** setting. Then every call answers `nil, "disabled on this server"`.

## Recipe { #recipe }

<figure markdown="span">
  ![The Bank Interface block](../assets/images/banksystem/bank-interface-block.png){ width="160" .own-size }
</figure>

A **Bank Interface** is crafted from these items:

| | Left | Middle | Right |
|---|---|---|---|
| **Top** | Iron Nugget | Metal Case Block | Iron Nugget |
| **Middle** | Bank Transmitter Module | Hopper | Bank Receiver Module |
| **Bottom** | Iron Nugget | Circuit Board | Iron Nugget |

The parts are on [Blocks and recipes](blocks-and-recipes.md).

<figure markdown="span">
  ![Crafting recipe: Metal Case Block on top, a Bank Transmitter Module, a hopper and a Bank Receiver Module in the middle row, a Circuit Board below, iron nuggets in the corners make a Bank Interface](../assets/images/banksystem/recipe-bank-interface-block.png){ width="350" }
</figure>

## Whose accounts the computer uses

The player who places the block is its **owner**. Every call acts with the owner's rights, even while the owner is offline:

- The computer can use every account the owner is a member of: the personal account, shared accounts and company accounts.
- **Reading** (`accounts`, `balance`, `balances`) needs membership. **Depositing** needs **Allowed to deposit** on the account. **Withdrawing and transferring out** need **Allowed to withdraw** on the source account. See [Bank accounts](bank-accounts.md).
- The rights are checked on every call. If the owner loses a right, the call is refused from then on.
- A frozen account refuses deposits, withdrawals and transfers.
- Another player who places the block becomes its owner. A block placed without a player has no owner and refuses every call.

The transaction ledger records what the block does as actions of its owner, with the note *computer interface*.

## Items in and out

The block has two item buffers of 27 slots each, and no screen. Use hoppers or pipes on any side:

- **Input buffer:** items that go in are waiting to be deposited. `deposit` moves them into an account. Items the bank can't store move to the output buffer.
- **Output buffer:** `withdraw` puts items here. A hopper or pipe takes them out.

You can't put items in by hand. Items in the buffers drop when you break the block. Transfers don't use the buffers.

## Item names

Functions that take an item accept one of three forms:

| Form | Example | Meaning |
|---|---|---|
| Item name | `"minecraft:diamond"` | The item without extra data. |
| `"money"` | `"money"` | The currency. Amounts are in currency units, for example 12.5. |
| Number | `1234` | A bank item number from `items`. Use it for variants, such as an enchanted book with a certain enchantment. |

If the name matches only variants with extra data, the call answers `several items are named <name>, use a number from items("<name>")`. Run `items` to find the number.

## Functions

`peripheral.find("bank_interface")` gives you a **bank_interface** object. These are its methods, written like a declaration in C++ or Java: what each one returns, its name, and what it takes. Call them with a dot, for example `bank.balance(12, "minecraft:diamond")`.

```cpp title="bank_interface"
// Item: an item name such as "minecraft:diamond", or a bank item number (int).
// A refused call returns nil and an error text instead (see Messages).
class bank_interface {
public:
    Account[]  accounts();
    ItemInfo[] items(string search);
    double     balance(int account, Item item);
    Balance[]  balances(int account);
    double     deposit(int account, Item item = nil, int amount = nil);  // nil: every item, all of it
    int        withdraw(int account, Item item, int amount);
    bool       transfer(int from, int to, Item item, double amount);
};

struct Account  { int nr; string name; string type; };  // type: "personal", "company" or "shared"
struct ItemInfo { int id; string item; string label; string[] tooltip; };
struct Balance  { int id; string item; string label; double balance; };
```

Lua itself knows only numbers, strings, `true`/`false` and tables. The types tell you which of them a method wants:

- `int` and `double` are numbers. `int` is a whole number, `double` may have decimals.
- `Balance[]` is a Lua list, a table numbered from 1. Go through it with `ipairs`.
- `Balance` and the other structs are tables with these fields, for example `bank.balances(12)[1].label`.

The account number is always the first argument. Amounts are in the units you see in the game: items, or currency units for money.

<div class="lua-api" markdown>

| Method | Example | What it does |
|---|---|---|
| `accounts()` | `local list = bank.accounts()` | Lists the accounts the owner can use. `type` is `"personal"`, `"company"` or `"shared"`. |
| `items(search)` | `local found = bank.items("diamond")` | Lists every bank item whose name contains the text `search`. `id` is the bank item number, `item` the item name, `label` the name shown in the game, `tooltip` a list of the tooltip lines. |
| `balance(account, item)` | `local n = bank.balance(12, "minecraft:diamond")` | Gives the balance of `item` in account `account`. `0` if the account holds none. |
| `balances(account)` | `local all = bank.balances(12)` | Lists every item in account `account` with its balance. |
| `deposit(account [, item [, amount]])` | `local credited = bank.deposit(12, "minecraft:diamond", 64)` | Moves items from the input buffer into account `account` and gives the amount credited. Without `item` it moves everything. With `item` it moves only that item. `amount` limits how many. |
| `withdraw(account, item, amount)` | `local moved = bank.withdraw(12, "minecraft:diamond", 16)` | Moves `amount` of `item` from account `account` to the output buffer and gives the number of items moved. It takes only what fits into the buffer. Money comes out as money items. |
| `transfer(from, to, item, amount)` | `bank.transfer(12, 7, "money", 12.5)` | Moves `amount` of `item` from account `from` to account `to` inside the bank. `to` can be any existing account. Gives `true`. |

</div>

`deposit` and `withdraw` count whole items, so `amount` must be a whole number of at least 1. `transfer` also accepts fractions, for example `0.5` of a currency unit.

### Messages

When a call is refused, you get `nil` and one of these texts:

| Text | What it means |
|---|---|
| `no access to account N` | The account doesn't exist, or the owner isn't a member. Both look the same on purpose. |
| `no permission to deposit on account N` | The owner lacks **Allowed to deposit**. |
| `no permission to withdraw on account N` | The owner lacks **Allowed to withdraw**. |
| `account N is frozen` | An admin froze the account. |
| `account N not found` | `transfer` target doesn't exist. |
| `account N cannot hold this item` | `transfer` target can't take this item. |
| `not enough funds` | The source account holds less than the amount. |
| `cannot transfer to the same account` | `from` and `to` are equal. |
| `amount must be positive` | `transfer` amount is zero or negative. |
| `amount must be a whole number of at least 1` | `deposit` or `withdraw` amount is not a whole number. |
| `amount too large` | `withdraw` amount is more than one call can move. |
| `unknown item X` | No bank item has this name or number. |
| `search text must not be empty` | `items("")`. |
| `no connection to the bank master` | On a slave server, the link to the master is down. |
| `disabled on this server` | An admin switched the integration off. |
| `no owner` | The block was placed without a player. |
| `internal error` | Something unexpected happened. The server log has details. |

## Example scripts

Every script starts the same way and stops with a message if there is no block:

```lua
local bank = peripheral.find("bank_interface")
if not bank then error("No Bank Interface next to this computer", 0) end
```

Save each script with `edit <name>.lua` as shown in [Computers and Lua](../computercraft.md#write-and-run-a-program).

??? example "List your accounts"

    ```lua title="accounts.lua"
    local bank = peripheral.find("bank_interface")
    if not bank then error("No Bank Interface next to this computer", 0) end

    local accounts, err = bank.accounts()
    if not accounts then error(err, 0) end

    for _, a in ipairs(accounts) do
      print(a.nr, a.type, a.name)
    end
    ```

    ```text title="Output"
    > accounts
    12 personal Savings
    34 company Mining Co.
    57 shared Farm Fund
    ```

??? example "Show the balances of an account"

    Run it with the account number: `balances 12`.

    ```lua title="balances.lua"
    local bank = peripheral.find("bank_interface")
    if not bank then error("No Bank Interface next to this computer", 0) end

    local nr = tonumber(({ ... })[1])
    if not nr then error("Usage: balances <account number>", 0) end

    local rows, err = bank.balances(nr)
    if not rows then error(err, 0) end

    for _, row in ipairs(rows) do
      print(row.label .. ": " .. row.balance)
    end
    ```

    ```text title="Output"
    > balances 12
    Dollar: 11345.5
    Diamond: 32
    Iron Ingot: 64
    Wheat: 120
    ```

??? example "Look up an item"

    Run it with a search word: `finditem diamond`. The `id` is the number you can use instead of the item name.

    ```lua title="finditem.lua"
    local bank = peripheral.find("bank_interface")
    if not bank then error("No Bank Interface next to this computer", 0) end

    local rows, err = bank.items(({ ... })[1] or "")
    if not rows then error(err, 0) end

    for _, row in ipairs(rows) do
      print(row.id, row.item, row.label)
    end
    ```

    ```text title="Output"
    > finditem diamond
    17 minecraft:diamond Diamond
    18 minecraft:diamond_block Block of Diamond
    203 minecraft:diamond_sword Diamond Sword
    211 minecraft:diamond_pickaxe Diamond Pickaxe
    ```

??? example "Deposit what a hopper delivers"

    Place a hopper that ends in the Bank Interface. Run it with the account number: `deposit 12`. It deposits whatever is in the input buffer.

    ```lua title="deposit.lua"
    local bank = peripheral.find("bank_interface")
    if not bank then error("No Bank Interface next to this computer", 0) end

    local nr = tonumber(({ ... })[1])
    if not nr then error("Usage: deposit <account number>", 0) end

    local amount, err = bank.deposit(nr)
    if not amount then error(err, 0) end
    print("Deposited " .. amount)
    ```

    ```text title="Output"
    > deposit 12
    Deposited 64
    ```

    To deposit only one item, add it: `bank.deposit(nr, "minecraft:diamond")`. To deposit at most 64: `bank.deposit(nr, "minecraft:diamond", 64)`.

??? example "Withdraw items"

    Place a hopper under the block, so it empties the output buffer. Run it like this: `withdraw 12 minecraft:diamond 5`.

    ```lua title="withdraw.lua"
    local bank = peripheral.find("bank_interface")
    if not bank then error("No Bank Interface next to this computer", 0) end

    local nr, item, amount = ...
    nr, amount = tonumber(nr), tonumber(amount)
    if not (nr and item and amount) then error("Usage: withdraw <account> <item> <amount>", 0) end

    local moved, err = bank.withdraw(nr, item, amount)
    if not moved then error(err, 0) end
    print("Moved " .. moved .. " to the output buffer")
    ```

    ```text title="Output"
    > withdraw 12 minecraft:diamond 5
    Moved 5 to the output buffer
    ```

??? example "Transfer money"

    Run it like this: `pay 12 34 money 25.5`. It moves 25.5 currency units from account 12 to account 34.

    ```lua title="pay.lua"
    local bank = peripheral.find("bank_interface")
    if not bank then error("No Bank Interface next to this computer", 0) end

    local from, to, item, amount = ...
    from, to, amount = tonumber(from), tonumber(to), tonumber(amount)
    if not (from and to and item and amount) then
      error("Usage: pay <from> <to> <item> <amount>", 0)
    end

    local ok, err = bank.transfer(from, to, item, amount)
    if ok then print("Done") else print("Refused: " .. err) end
    ```

    ```text title="Output"
    > pay 12 34 money 25.5
    Done
    ```

??? example "Balance on a monitor"

    Place a CC: Tweaked **Monitor** next to the computer. Run it with the account number: `balancemonitor 12`. It refreshes every 10 seconds. Stop it with **Ctrl+T**.

    ```lua title="balancemonitor.lua"
    local bank = peripheral.find("bank_interface")
    local mon = peripheral.find("monitor")
    if not bank then error("No Bank Interface next to this computer", 0) end
    if not mon then error("No monitor next to this computer", 0) end

    local nr = tonumber(({ ... })[1])
    if not nr then error("Usage: balancemonitor <account number>", 0) end

    mon.setTextScale(0.5)

    while true do
      local rows, err = bank.balances(nr)
      mon.clear()
      mon.setCursorPos(1, 1)
      mon.write("Account " .. nr)
      if not rows then
        mon.setCursorPos(1, 2)
        mon.write(err)
      else
        for i, row in ipairs(rows) do
          mon.setCursorPos(1, i + 1)
          mon.write(row.label .. ": " .. row.balance)
        end
      end
      sleep(10)
    end
    ```

    ```text title="On the monitor"
    Account 12
    Dollar: 11345.5
    Diamond: 32
    Iron Ingot: 64
    ```

## If something goes wrong

| What you see | Why | What to do |
|---|---|---|
| `peripheral.find` returns `nil` | The block doesn't touch the computer, or the computer is off. | Place them side by side and right-click the computer. |
| `disabled on this server` | An admin switched the ComputerCraft integration off. | Ask the admin. |
| `no access to account N` | The account number is wrong, or you aren't a member. | Run `accounts.lua` for the numbers you can use. |
| A deposit credits `0` | The input buffer is empty, or the items can't be banked. | Check the hopper. Damaged and enchanted items aren't bankable. See [Bank accounts](bank-accounts.md). |
| `no permission to withdraw on account N` | The owner of the block isn't allowed to withdraw. | Ask the account's manager for the right, or use another account. |

## Bank Display { #bank-display }

The [Bank Display](displays.md) is a wall screen that shows an account. With CC: Tweaked it is also a peripheral: a computer can choose what the display shows and draw its own lines, boxes and text on top of it. You find it with `peripheral.find("bank_display")`. The recipe is on [Blocks and recipes](blocks-and-recipes.md).

Place the computer next to **any** block of a screen. The whole screen is one peripheral, however many blocks it has. The player who placed the display is its **owner**, like for the Bank Interface.

### Choosing what it shows

The functions do what the **Configure Display** window does. They act with the owner's rights, and the ComputerCraft integration setting is checked on every call.

```cpp title="bank_display"
// A refused call returns nil and an error text instead (see Messages).
// The drawing functions (drawLine, drawLineSeries, drawRect, drawPoint, drawText, render,
// getCanvasSize, getId) are on the page "Display drawing".
class bank_display {
public:
    string    getDisplayType();
    int       getAccount();
    Account[] accounts();
    bool      configure(string type, int account);
};

struct Account { int nr; string name; string type; };  // type: "personal", "company" or "shared"
```

<div class="lua-api" markdown>

| Method | Example | What it does |
|---|---|---|
| `getDisplayType()` | `local kind = display.getDisplayType()` | Gives `"overview"` (the balances), `"history"` (the balance chart) or `"none"` while the display isn't set up. |
| `getAccount()` | `local nr = display.getAccount()` | Gives the number of the shown account. Gives nothing while no account is set. |
| `accounts()` | `local list = display.accounts()` | Lists the accounts the display can show: those the owner is a member of. |
| `configure(type, account)` | `display.configure("history", 12)` | Sets the display type and the account at once, like **Save** in the Configure Display window. `type` is `"overview"` or `"history"`. The owner must be a member of the account. Gives `true`. |

</div>

### Drawing

The drawing functions are the same on every display, so they have [their own page](../computercraft-drawing.md): lines, rectangles, points and text in pixels of the display, or on the balance chart in time and balance. Drawing needs no owner. It only needs the ComputerCraft integration to be on and obeys the two [limits](../computercraft-drawing.md#limits) of that page.

### Bank Display messages { #bank-display-messages }

Besides the messages of the [Bank Interface](#messages) (`no access to account N`, `no owner`, `disabled on this server`, `internal error`) and of [Display drawing](../computercraft-drawing.md#messages), `configure` answers:

| Text | What it means |
|---|---|
| `type must be "overview" or "history"` | `type` is something else. |

??? example "Mark a balance on the history chart"

    Shows the history of an account and draws a red line at a balance of 1000, with a label. Run it with the account number: `balancemark 12`. A display next to the computer is needed. The line follows the chart when you zoom or move it.

    ```lua title="balancemark.lua"
    local display = peripheral.find("bank_display")
    if not display then error("No Bank Display next to this computer", 0) end

    local nr = tonumber(({ ... })[1])
    if not nr then error("Usage: balancemark <account number>", 0) end

    local LEVEL = 1000
    local RED = 0xFF5555

    local ok, err = display.configure("history", nr)
    if not ok then error(err, 0) end

    while true do
      local now = os.epoch("utc")
      -- chart space: x = time in epoch ms, y = balance
      display.drawLine(now - 24 * 3600 * 1000, LEVEL, now + 3600 * 1000, LEVEL, RED, "chart")
      display.drawText(now - 24 * 3600 * 1000, LEVEL, "goal " .. LEVEL, RED, "chart")
      display.render()
      sleep(10)
    end
    ```

## Related pages

- [Computers and Lua](../computercraft.md): placing a computer and running your first program.
- [Display drawing](../computercraft-drawing.md): the drawing functions of the Bank Display and the Market Display.
- [Bank Display](displays.md): building a screen and setting it up by hand.
- [Automation](automation.md): the Bank Upload and Download Blocks, without a computer.
- [Bank accounts](bank-accounts.md): who may do what on an account.
- [Market Interface](../stockmarket/computercraft.md): the same for trading.
