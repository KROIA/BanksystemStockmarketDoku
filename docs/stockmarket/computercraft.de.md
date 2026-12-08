---
title: "Marktschnittstelle"
description: "Lies Preise und handle von einem CC: Tweaked-Computer aus mit der Marktschnittstelle: Märkte auflisten, Orders platzieren und stornieren in Lua."
tags: ["ComputerCraft", "CC Tweaked", "Lua", "Marktschnittstelle"]
---

# Marktschnittstelle { #market-interface }

Die **Marktschnittstelle** verbindet einen CC: Tweaked-Computer mit dem Aktienmarkt. Ein Lua-Programm auf dem Computer kann die Märkte auflisten, Preise lesen, Market-Orders und Limit-Orders platzieren, deine offenen Orders auflisten und stornieren.

Neu bei Computern? Lies zuerst [Computer und Lua](../computercraft.md). Dort steht, wie du einen Computer aufstellst, ein Programm schreibst und den Block findest.

<figure markdown="span">
  ![Eine Marktschnittstelle mit einem erweiterten Computer daneben und darüber einem 3x2-Monitor, der die Marktpreise zeigt](../assets/images/stockmarket/market-interface-setup.png){ width="600" }
</figure>

## Bevor du anfängst { #before-you-start }

- **CC: Tweaked** muss installiert sein. Ohne es kannst du den Block weder herstellen noch nutzen. Für Minecraft 1.21.2, 1.21.3, 1.21.5, 1.21.6, 1.21.9 und 1.21.10 gibt es kein CC: Tweaked, deshalb enthält die Mod für diese Versionen den Block gar nicht.
- Ein Server-Admin kann den Block mit der Einstellung **ComputerCraft-Integration** einer der beiden Mods ausschalten. Dann antwortet jeder Aufruf `nil, "disabled on this server"`.
- Du brauchst Geld oder Items auf einem [Bankkonto](../banksystem/bank-accounts.md), wie beim [normalen Handel](trading.md).

## Rezept { #recipe }

<figure markdown="span">
  ![Der Block Marktschnittstelle](../assets/images/stockmarket/market-interface-block.png){ width="160" .own-size }
</figure>

Eine **Marktschnittstelle** stellst du aus diesen Items her:

| | Links | Mitte | Rechts |
|---|---|---|---|
| **Oben** | Eisenklumpen | Smaragd | Eisenklumpen |
| **Mitte** | Print Platine | Metall Gehäuse Block | Print Platine |
| **Unten** | Eisenklumpen | Bank Sender Modul | Eisenklumpen |

Die Print Platine, der Metall Gehäuse Block und das Bank Sender Modul kommen aus BankSystem. Siehe [BankSystem: Blöcke und Rezepte](../banksystem/blocks-and-recipes.md).

<figure markdown="span">
  ![Rezept: Eisenklumpen in den Ecken, ein Smaragd oben, Print Platinen neben einem Metall Gehäuse Block und ein Bank Sender Modul darunter ergeben eine Marktschnittstelle](../assets/images/stockmarket/recipe-market-interface-block.png){ width="350" }
</figure>

## Mit wessen Konten der Computer arbeitet { #whose-accounts-the-computer-uses }

Der Spieler, der den Block aufstellt, ist sein **Besitzer**. Jede Order arbeitet mit den Konten und Rechten des Besitzers, auch wenn der Besitzer offline ist, und durchläuft dieselben Prüfungen wie eine Order vom Handelsbildschirm: Kontorechte, gesperrte Konten, Grenze der Ordergröße, Handels-Cooldown, Handelszeiten und reservierte Beträge.

- Der Computer kann nur mit Konten handeln, auf denen der Besitzer sowohl **Erlaubt einzuzahlen** als auch **Erlaubt abzuheben** hat, oder mit dem persönlichen Konto des Besitzers. `accounts()` listet genau diese Konten.
- Ein anderer Spieler, der den Block aufstellt, wird sein Besitzer. Ein Block, der ohne Spieler aufgestellt wurde, hat keinen Besitzer und lehnt jeden Aufruf ab.
- Der Block sieht jeden Markt auf dem Server. Auf einem Server, der mit einem Master verbunden ist, gehen Orders wie die Orders eines Spielers an den Master.

## Item-Namen { #item-names }

Du nennst einen Markt über sein Item, auf eine von zwei Arten: mit dem Item-Namen, etwa `"minecraft:diamond"`, oder mit der Bank-Item-Nummer `id`, die `list()` zeigt. Nimm die Nummer für Varianten mit Zusatzdaten, etwa ein verzaubertes Buch mit einer bestimmten Verzauberung. Passt der Name nur auf solche Varianten, antwortet der Aufruf `several items are named <name>, use a number from items("<name>")`: Die Funktion [`items`](../banksystem/computercraft.md#functions) des Bank-Interface findet die Nummer. Geld hat keinen Markt.

## Funktionen { #functions }

Der Peripherie-Typ ist `market_interface`. Preise und Beträge sind Dezimalzahlen in den Einheiten, die das Spiel zeigt: Eine Menge von `0.5` ist ein halbes Item. Mengen und Preise werden auf zwei Nachkommastellen gerundet, also wird eine Menge unter `0.005` mit `invalid amount` abgelehnt.

| Funktion | Gibt zurück |
|---|---|
| `accounts()` | Eine Liste von `{ nr, name, type }`, eine pro Konto, mit dem der Computer handeln kann. `type` ist `"personal"`, `"company"` oder `"shared"`. |
| `list()` | Eine Liste von `{ id, item, label, price, open }`, eine pro Markt. `id` ist die Bank-Item-Nummer, `item` der Item-Name, `label` der Name, den das Spiel zeigt, `price` der aktuelle Preis. `open` ist `true`, wenn der Markt gerade Orders annimmt: Er ist innerhalb seiner Handelszeiten und nicht von einem Admin pausiert (**In Wartung**). |
| `price(item)` | Den aktuellen Preis des Marktes des Items als Zahl. |
| `buy(account, item, amount)` | `true`, sobald die Market-Order angenommen ist. Eine Market-Order kauft sofort zu den besten angebotenen Preisen. |
| `sell(account, item, amount)` | `true`, sobald die Market-Order angenommen ist. |
| `limit(account, item, amount, price)` | Die Nummer der Order. Ein positiver `amount` kauft, ein negativer `amount` verkauft. Sie wird zu `price` oder besser ausgeführt und wartet bis dahin im Orderbuch. |
| `orders(account)` | Eine Liste der offenen Limit-Orders des Kontos: `{ id, item, type, amount, filled, price }`. `type` ist `"buy"` oder `"sell"`, `amount` die Größe der Order, `filled` wie viel schon erledigt ist. |
| `cancel(orderID)` | `true`, wenn eine offene Limit-Order des Besitzers mit dieser Nummer storniert wurde. |

Die Kontonummer ist das erste Argument von `buy`, `sell`, `limit` und `orders`. Mengen und Preise müssen größer als 0 sein. `buy` und `sell` nehmen immer eine positive Menge.

`true` von `buy` oder `sell` heißt, die Order wurde angenommen, nicht, dass sie vollständig ausgeführt wurde. Eine Market-Order mit zu wenig Volumen auf der Gegenseite wird nur teilweise ausgeführt, wie auf dem Handelsbildschirm. Schau auf dein Bankkonto oder in `orders`, um das Ergebnis zu sehen.

### Meldungen { #messages }

Wird ein Aufruf abgelehnt, bekommst du `nil` und einen dieser Texte:

| Text | Was es bedeutet |
|---|---|
| `unknown item X` | Kein Item hat diesen Namen oder diese Nummer. |
| `no market for X` | Das Item gibt es, aber es hat keinen Markt, zum Beispiel Geld. |
| `no access to account N` | Das Konto gibt es nicht, oder der Besitzer kann es nicht nutzen. Beides sieht absichtlich gleich aus. |
| `no permission to deposit on account N` | Dem Besitzer fehlt **Erlaubt einzuzahlen**. |
| `no permission to withdraw on account N` | Dem Besitzer fehlt **Erlaubt abzuheben**. |
| `account N is frozen` | Ein Admin hat das Konto gesperrt. |
| `not enough money` | Ein Kauf braucht mehr Geld, als das Konto frei hat. |
| `not enough items` | Ein Verkauf braucht mehr Items, als das Konto frei hat. |
| `market closed` | Der Markt ist außerhalb der Handelszeiten oder in Wartung. |
| `order too large (max N)` | Die Grenze der Ordergröße des Marktes ist N Items. |
| `trading too fast, retry in N ms` | Der Handels-Cooldown läuft noch. |
| `invalid amount`, `invalid price` | Der Markt hat die Zahl abgelehnt, zum Beispiel weil sie zu klein ist. |
| `no open order N` | `cancel`: Der Besitzer hat keine offene Limit-Order mit dieser Nummer. |
| `trading paused until the server restarts (currency changed)` | Ein Admin hat die Währung geändert. Der Handel geht nach einem Neustart weiter. |
| `no connection to the master server` | Auf einem Slave-Server ist die Verbindung zum Master unterbrochen. |
| `refused by the master server` | Der Master hat die Order aus einem eigenen Grund abgelehnt. |
| `disabled on this server` | Ein Admin hat die Integration ausgeschaltet. |
| `no owner` | Der Block wurde ohne Spieler aufgestellt. |
| `internal error` | Etwas Unerwartetes ist passiert. Das Server-Log hat Details. |

## Beispielskripte { #example-scripts }

Jedes Skript beginnt gleich und bricht mit einer Meldung ab, wenn kein Block da ist:

```lua
local market = peripheral.find("market_interface")
if not market then error("No Market Interface next to this computer", 0) end
```

Speichere jedes Skript mit `edit <name>.lua`, wie unter [Computer und Lua](../computercraft.md#write-and-run-a-program) gezeigt.

### Die Märkte auflisten { #list-the-markets }

```lua title="markets.lua"
local market = peripheral.find("market_interface")
if not market then error("No Market Interface next to this computer", 0) end

local rows, err = market.list()
if not rows then error(err, 0) end

for _, m in ipairs(rows) do
  print(m.id, m.label, m.price, m.open and "" or "(closed)")
end
```

### Einen Preis lesen { #read-one-price }

Starte es so: `price minecraft:diamond`.

```lua title="price.lua"
local market = peripheral.find("market_interface")
if not market then error("No Market Interface next to this computer", 0) end

local item = ({ ... })[1]
if not item then error("Usage: price <item>", 0) end

local price, err = market.price(item)
if price then print(item .. ": " .. price) else print("Refused: " .. err) end
```

### Kaufen und verkaufen { #buy-and-sell }

Finde zuerst deine Kontonummer mit `market.accounts()`. Dieses Skript kauft oder verkauft zum Marktpreis. Starte es so: `trade buy 12 minecraft:diamond 5`.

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

### Eine Limit-Order platzieren und stornieren { #place-and-cancel-a-limit-order }

Starte `limit 12 minecraft:diamond 5 80`, um 5 zu 80 oder weniger zu kaufen. Mit einer negativen Menge verkaufst du. Das Skript gibt die Ordernummer aus. Storniere sie mit `cancel <number>`.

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

### Deine offenen Orders auflisten { #list-your-open-orders }

Starte es mit der Kontonummer: `myorders 12`.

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

### Preisticker auf einem Monitor { #price-ticker-on-a-monitor }

Stelle einen **Monitor** von CC: Tweaked neben den Computer. Er zeigt bis zu zehn Märkte und aktualisiert alle 10 Sekunden. Stoppe ihn mit **Strg+T**.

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

### Ein einfacher Auto-Trader { #a-simple-auto-trader }

Dieses Skript prüft alle 30 Sekunden einen Preis. Es kauft, wenn der Preis unter `BUY_BELOW` liegt, und verkauft, wenn er über `SELL_ABOVE` liegt. Es nutzt dein erstes Konto, mit dem du handeln kannst.

!!! warning "Es handelt mit echtem Geld"
    Das Skript gibt Geld und Items deines Kontos aus. Fang mit einem kleinen `AMOUNT` an und mit einem Markt, bei dem du einen Verlust verkraftest. Stoppe es mit **Strg+T**.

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

## Wenn etwas nicht klappt { #if-something-goes-wrong }

| Was du siehst | Warum | Was du tun kannst |
|---|---|---|
| `peripheral.find` gibt `nil` zurück | Der Block berührt den Computer nicht, oder der Computer ist aus. | Stelle sie nebeneinander und klicke den Computer mit Rechts an. |
| `unknown item X` oder `no market for X` | Der Item-Name stimmt nicht, oder das Item hat keinen Markt. | Starte `markets.lua` für die Namen und Nummern. |
| `trading too fast, retry in N ms` | Du hast Orders schneller platziert, als der Handels-Cooldown erlaubt. | Füge `sleep(1)` zwischen den Orders ein. |
| `not enough money` oder `not enough items` | Dem Konto fehlen Mittel, oder sie sind durch offene Orders reserviert. | Zahle mehr ein, oder storniere eine Order. Siehe [Grundlagen des Handels](trading.md#where-the-money-and-items-come-from). |
| `no access to account N` | Die Kontonummer stimmt nicht, oder du kannst damit nicht handeln. | Nutze eine Nummer aus `market.accounts()`. |

## Verwandte Seiten { #related-pages }

- [Computer und Lua](../computercraft.md): einen Computer aufstellen und dein erstes Programm starten.
- [Grundlagen des Handels](trading.md): Market-Orders, Limit-Orders und die Meldungen des Handelsbildschirms.
- [Bank-Interface](../banksystem/computercraft.md): Kontostände lesen und Items von einem Computer aus bewegen.
