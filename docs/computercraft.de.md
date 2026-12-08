---
title: "Computer und Lua"
description: "Dein erstes Lua-Programm mit CC: Tweaked: Computer aufstellen, Bank-Interface oder Marktschnittstelle anschließen, ein Skript schreiben und starten."
tags: ["ComputerCraft", "CC Tweaked", "Lua", "Computer", "Peripherie", "Skripte", "Programmieren"]
---

# Computer und Lua { #computers-and-lua }

Mit der Mod **CC: Tweaked** (ComputerCraft) baust du Computer im Spiel und programmierst sie in Lua. BankSystem und StockMarket fügen je einen Block hinzu, der einen Computer mit der Bank oder dem Markt verbindet: das [Bank-Interface](banksystem/computercraft.md) und die [Marktschnittstelle](stockmarket/computercraft.md). Diese Seite bringt dich von null zu einem laufenden Programm. Die beiden Blockseiten listen dann jede Funktion und geben dir Skripte zum Kopieren.

## Bevor du anfängst { #before-you-start }

- CC: Tweaked ist auf deinem Server oder in deinem Spiel installiert. Die beiden Interface-Blöcke gibt es nur damit.
- Für einige Minecraft-Versionen gibt es kein CC: Tweaked: 1.21.2, 1.21.3, 1.21.5, 1.21.6, 1.21.9 und 1.21.10. Dort kannst du die Interface-Blöcke nicht nutzen.
- Du hast einen **Computer** aus CC: Tweaked. Sein Rezept steht im Rezeptbuch oder in JEI, falls du es hast. Ein **Fortgeschrittener Computer** funktioniert genauso und zeigt zusätzlich Farben.
- Du hast den Interface-Block, den du nutzen willst. Rezepte: [Bank-Interface](banksystem/computercraft.md#recipe) und [Marktschnittstelle](stockmarket/computercraft.md#recipe).

## Den Block mit einem Computer verbinden { #connect-the-block-to-a-computer }

1. Stelle den **Computer** auf.
2. Stelle den Interface-Block so auf, dass er den Computer an einer beliebigen Seite berührt. Du musst den Block selbst aufstellen: Der Spieler, der ihn aufstellt, ist sein **Besitzer**, und der Computer handelt mit den Bankkonten des Besitzers.
3. Klicke den Computer mit Rechts an, um sein Fenster zu öffnen.

Der Computer sieht den Block als **Peripheriegerät**. Er braucht kein Kabel. Ein Computer, der nicht neben dem Block steht, erreicht ihn über ein kabelgebundenes Modem und Kabel von CC: Tweaked. Das Gerät heißt dann zum Beispiel `bank_interface_0` statt wie eine Seite.

## Ein Programm schreiben und starten { #write-and-run-a-program }

CC: Tweaked bringt einen kleinen Texteditor mit. Schreibe damit ein Programm, das alles auflistet, was der Computer sieht.

1. Tippe im Fenster des Computers `edit peripherals.lua` und drücke Enter. Der Editor öffnet sich.
2. Tippe dieses Programm:

    ```lua
    for _, name in ipairs(peripheral.getNames()) do
      print(name, peripheral.getType(name))
    end
    ```

3. Drücke **Strg**. Unten erscheint ein Menü. Wähle mit den Pfeiltasten **Save** und drücke Enter. Drücke dann noch einmal **Strg** und wähle **Exit**.
4. Tippe `peripherals` und drücke Enter. Das Programm läuft.

Mit einem Interface-Block links und einem Monitor oben siehst du etwa Folgendes:

```text
left    bank_interface
top     monitor
```

Das zweite Wort ist der **Typ**. Das Bank-Interface hat den Typ `bank_interface`, die Marktschnittstelle den Typ `market_interface`. Fehlt ein Block in der Liste, berührt er den Computer nicht.

Ein Programm bleibt auf dem Computer. Du startest es jederzeit wieder, indem du seinen Namen tippst, und änderst es mit `edit peripherals.lua`. Ein Programm, das noch läuft, stoppst du mit **Strg** + **T**.

## Das Peripheriegerät im Programm nutzen { #use-the-peripheral-in-a-program }

Den Block holst du im Programm auf zwei Arten:

```lua
local bank = peripheral.find("bank_interface")   -- finds it on any side
local same = peripheral.wrap("left")             -- the block on one side
```

`peripheral.find` gibt `nil` zurück, wenn es keinen solchen Block gibt. Die Skripte auf den Blockseiten beginnen alle mit dieser Prüfung.

So siehst du, welche Funktionen ein Block bietet:

```lua
local bank = peripheral.find("bank_interface")
print(table.concat(peripheral.getMethods(peripheral.getName(bank)), " "))
```

Für die Marktschnittstelle nimmst du `market_interface`.

## Was ein Aufruf zurückgibt { #what-a-call-returns }

Jede Funktion beider Blöcke folgt denselben zwei Regeln:

- **Ein Aufruf, der klappt, gibt seinen Wert zurück.** Zum Beispiel gibt `bank.balance(3, "minecraft:diamond")` eine Zahl zurück.
- **Ein abgelehnter Aufruf gibt `nil` und einen Text zurück.** Du bekommst zwei Werte: `local value, err = bank.balance(...)`. Ist `value` gleich `nil`, sagt `err` den Grund, zum Beispiel `no access to account 3`.

Ein Aufruf mit einem Argument der falschen Art, etwa einem Text statt einer Zahl, stoppt das Programm stattdessen mit einem Fehler.

Die Texte stehen bei jedem Block. Zwei davon können bei jedem Aufruf vorkommen:

| Text | Was es bedeutet | Was du tun kannst |
|---|---|---|
| `disabled on this server` | Ein Server-Admin hat die **ComputerCraft-Integration** ausgeschaltet. | Frage den Admin. |
| `no owner` | Der Block wurde ohne Spieler aufgestellt, zum Beispiel von einem Werfer. | Baue den Block ab und stelle ihn von Hand auf. |

## Fehler im Skript behandeln { #handling-errors-in-a-script }

Ein Skript, das handelt, sollte jeden Aufruf prüfen. Dieses Muster passt für alle Funktionen:

```lua
local ok, err = market.buy(account, "minecraft:diamond", 1)
if not ok then
  print("Refused: " .. err)
  return
end
```

`ok` ist der zurückgegebene Wert. Bei Funktionen, die eine Zahl zurückgeben, nimmst du dasselbe Muster mit einem besseren Namen.

## Aufrufe und Ereignisse { #calls-and-events }

- **Jeder Aufruf dauert mindestens einen Spieltick.** Die Funktionen der Blöcke laufen im Haupt-Thread des Servers, also wartet der Computer bis zum nächsten Tick (1/20 Sekunde) auf die Antwort. Eine Schleife mit 100 Aufrufen dauert etwa 5 Sekunden. Auf einem Server, der mit einem Master verbunden ist, wartet der Computer zusätzlich auf die Antwort des Masters.
- **Während ein Aufruf wartet, gehen andere Ereignisse verloren.** Tastendrücke, Redstone-Änderungen oder Timer, die während des Aufrufs ankommen, sieht der Code nicht, der den Aufruf gemacht hat. Willst du auf Ereignisse reagieren, während ein Skript handelt, lass die beiden Teile mit `parallel.waitForAny` nebeneinander laufen. Jeder Teil bekommt dann jedes Ereignis:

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

- **Die Blöcke senden keine Ereignisse.** Nichts meldet dem Computer, dass Items im Puffer angekommen sind oder eine Order ausgeführt wurde. Frag den Block in einer Schleife mit `sleep` zwischen den Abfragen, wie es die Beispielskripte tun.

## Beide Blöcke an einem Computer { #both-blocks-on-one-computer }

Ein Computer kann das Bank-Interface und die Marktschnittstelle zusammen nutzen. Stell beide Blöcke an den Computer, oder verbinde sie mit **Wired Modems** und **Networking Cable** von CC: Tweaked. Setz ein Modem an den Computer und eines an jeden Block, verbinde sie mit Kabel und klick jedes Modem an einem Block mit Rechts an: Sein Ring wird rot, und der Chat nennt das Peripheriegerät. `peripheral.find` findet die Blöcke dann über das Kabel.

Dieses Skript verkauft, was ein Trichter bringt. Ein Trichter füllt den Eingangspuffer des Bank-Interface mit Diamanten. Alle 10 Sekunden zahlt das Skript sie ein, verkauft sie am Markt und zeigt das Geld auf einem Monitor.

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

Der Markt verkauft zu den besten angebotenen Preisen. Wenn der Preis wichtig ist, prüf ihn vorher: Siehe den automatischen Händler auf der Seite [Marktschnittstelle](stockmarket/computercraft.md).

## Tipps { #tips }

- Nutze `sleep(10)` in Schleifen. Eine Schleife ohne Pause lässt den Computer mit *Too long without yielding* anhalten.
- `textutils.serialise(value)` macht aus einer Tabelle einen Text, also zeigt `print(textutils.serialise(rows))`, was eine Funktion zurückgegeben hat. So findest du am schnellsten heraus, was in einem Ergebnis steckt.
- Drücke **Strg+T**, um ein Programm zu stoppen, das wartet oder läuft.

## Verwandte Seiten { #related-pages }

- [Bank-Interface](banksystem/computercraft.md): Konten lesen, einzahlen, abheben und überweisen von einem Computer aus.
- [Marktschnittstelle](stockmarket/computercraft.md): Preise lesen und Orders von einem Computer aus platzieren.
- [Bankkonten](banksystem/bank-accounts.md): die Rechte, die ein Computer auf einem Konto braucht.
