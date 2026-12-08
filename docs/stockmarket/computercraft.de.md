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

`peripheral.find("market_interface")` gibt dir ein Objekt vom Typ **market_interface**. Das sind seine Methoden, geschrieben wie eine Deklaration in C++ oder Java: was jede zurückgibt, ihr Name und was sie nimmt. Du rufst sie mit einem Punkt auf, zum Beispiel `market.price("minecraft:diamond")`.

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

Lua selbst kennt nur Zahlen, Strings, `true`/`false` und Tabellen. Die Typen sagen dir, was eine Methode davon will:

- `int`, `long`, `double` sind Zahlen. `int` und `long` sind ganze Zahlen, `double` darf Nachkommastellen haben.
- `Market[]` ist eine Lua-Liste, eine ab 1 nummerierte Tabelle. Geh sie mit `ipairs` durch.
- `Market` und die anderen Structs sind Tabellen mit diesen Feldern, zum Beispiel `market.list()[1].price`.

Preise und Beträge sind Dezimalzahlen in den Einheiten, die das Spiel zeigt: Eine Menge von `0.5` ist ein halbes Item. Mengen und Preise werden auf zwei Nachkommastellen gerundet, also wird eine Menge unter `0.005` mit `invalid amount` abgelehnt.

<div class="lua-api" markdown>

| Methode | Was sie tut |
|---|---|
| `accounts()` | Listet die Konten, mit denen der Computer handeln kann. `type` ist `"personal"`, `"company"` oder `"shared"`. |
| `list()` | Listet alle Märkte. `id` ist die Bank-Item-Nummer, `item` der Item-Name, `label` der Name, den das Spiel zeigt, `price` der aktuelle Preis. `open` ist `true`, wenn der Markt gerade Orders annimmt: Er ist innerhalb seiner Handelszeiten und nicht von einem Admin pausiert (**In Wartung**). |
| `price(item)` | Gibt den aktuellen Preis des Marktes von `item`. |
| `buy(account, item, amount)` | Kauft `amount` von `item` für das Konto mit der Nummer `account` mit einer Market-Order. Eine Market-Order kauft sofort zu den besten angebotenen Preisen. Gibt `true`, sobald die Order angenommen ist. |
| `sell(account, item, amount)` | Verkauft `amount` von `item` aus dem Konto `account` mit einer Market-Order. Gibt `true`, sobald die Order angenommen ist. |
| `limit(account, item, amount, price)` | Setzt eine Limit-Order für das Konto `account`. Ein positiver `amount` kauft, ein negativer `amount` verkauft. Sie wird zu `price` oder besser ausgeführt und wartet bis dahin im Orderbuch. Gibt die Nummer der Order. |
| `orders(account)` | Listet die offenen Limit-Orders des Kontos `account`. `type` ist `"buy"` oder `"sell"`, `amount` die Größe der Order, `filled` wie viel schon erledigt ist. |
| `cancel(orderID)` | Storniert eine offene Limit-Order des Besitzers über ihre Nummer. Gibt `true`, wenn sie storniert wurde. |

</div>

Mengen und Preise müssen größer als 0 sein. `buy` und `sell` nehmen immer eine positive Menge.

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

??? example "Die Märkte auflisten"

    ```lua title="markets.lua"
    local market = peripheral.find("market_interface")
    if not market then error("No Market Interface next to this computer", 0) end

    local rows, err = market.list()
    if not rows then error(err, 0) end

    for _, m in ipairs(rows) do
      print(m.id, m.label, m.price, m.open and "" or "(closed)")
    end
    ```

    ```text title="Ausgabe"
    > markets
    5 Iron Ingot 18.23
    9 Gold Ingot 42.17
    17 Diamond 159.62
    21 Emerald 101.07
    30 Wheat 2.03 (closed)
    ```

??? example "Einen Preis lesen"

    Starte es so: `price minecraft:diamond`.

    ```lua title="price.lua"
    local market = peripheral.find("market_interface")
    if not market then error("No Market Interface next to this computer", 0) end

    local item = ({ ... })[1]
    if not item then error("Usage: price <item>", 0) end

    local price, err = market.price(item)
    if price then print(item .. ": " .. price) else print("Refused: " .. err) end
    ```

    ```text title="Ausgabe"
    > price minecraft:diamond
    minecraft:diamond: 159.62
    ```

??? example "Kaufen und verkaufen"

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

    ```text title="Ausgabe"
    > trade buy 12 minecraft:diamond 5
    Order accepted
    ```

??? example "Eine Limit-Order platzieren und stornieren"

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

    ```text title="Ausgabe"
    > limit 12 minecraft:diamond 5 80
    Order 48213 placed
    > cancel 48213
    Cancelled
    ```

??? example "Deine offenen Orders auflisten"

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

    ```text title="Ausgabe"
    > myorders 12
    48213 buy minecraft:diamond 0/5 at 80
    48220 sell minecraft:emerald 2/10 at 105.5
    ```

??? example "Preisticker auf einem Monitor"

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

    ```text title="Auf dem Monitor"
    Market prices
    Iron Ingot  18.23
    Copper Ingot  7.82
    Gold Ingot  42.17
    Diamond  159.62
    ```

---

## Trading-Bots { #trading-bots }

Diese Skripte laufen von allein und handeln für dich, solange der Computer an ist. Lies die Warnung in jedem, bevor du es startest.

??? example "Ein einfacher Auto-Trader"

    Dieses Skript prüft alle 30 Sekunden einen Preis. Wenn es nichts hält und der Preis unter `BUY_BELOW` liegt, kauft es einmal `AMOUNT` Items. Die hält es, bis der Preis über `SELL_ABOVE` liegt, verkauft sie und fängt von vorn an. In den Einstellungen des Computers merkt es sich, ob es Items hält, damit es nach einem Neustart nicht zweimal kauft. Es nutzt dein erstes Konto, mit dem du handeln kannst.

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

    -- Remember across restarts whether we hold the bought items.
    settings.load()
    local holding = settings.get("trader.holding", false)
    local function setHolding(value)
      holding = value
      settings.set("trader.holding", value)
      settings.save()
    end

    while true do
      local price, perr = market.price(ITEM)
      if not price then
        print("Price: " .. perr)
      elseif not holding and price < BUY_BELOW then
        local ok, e = market.buy(account, ITEM, AMOUNT)
        if ok then setHolding(true) end
        print("Price " .. price .. ": " .. (ok and "bought, now holding" or ("buy refused: " .. e)))
      elseif holding and price > SELL_ABOVE then
        local ok, e = market.sell(account, ITEM, AMOUNT)
        if ok then setHolding(false) end
        print("Price " .. price .. ": " .. (ok and "sold" or ("sell refused: " .. e)))
      else
        print("Price " .. price .. ": " .. (holding and "holding" or "waiting"))
      end
      sleep(30)
    end
    ```

    <figure markdown="span">
      ![Kerzendiagramm: Der Preis schwankt zwischen 75 und 130. Der Bot kauft jedes Mal einmal, wenn der Preis unter 90 fällt, hält, und verkauft einmal, wenn er über 110 steigt](../assets/images/stockmarket/trader-bot-de.gif){ width="800" .own-size }
      <figcaption>Was der Trader auf einer erfundenen Preiskurve tut: blaue Dreiecke sind Käufe, orange Verkäufe.</figcaption>
    </figure>

??? example "Ein Grid-Trading-Bot"

    Ein Grid-Bot verteilt Limit-Orders über einen Preisbereich, das Gitter (Grid). Dieser hat alle 5 eine Stufe, von 80 bis 120. Er beginnt mit einer Kauforder auf jeder Stufe unter dem aktuellen Preis. Wird eine Kauforder ausgeführt, setzt er eine Verkaufsorder eine Stufe höher. Wird diese ausgeführt, setzt er die Kauforder wieder. So bringt jede Runde die Stufe, 5 pro Item, solange der Preis innerhalb des Gitters auf und ab geht. Fällt der Preis unter das Gitter, behält der Bot, was er gekauft hat, bis der Preis zurückkommt. Steigt er über das Gitter, wartet der Bot.

    Der Bot prüft seine Orders alle 10 Sekunden. Eine Order, die aus `orders` verschwunden ist, gilt als ausgeführt, also storniere die Orders des Bots nicht von Hand, solange er läuft. **Strg+T** stoppt ihn und storniert seine offenen Orders. Die Kauforders sperren ihr Geld im Konto, bis sie ausgeführt sind, also braucht das Konto genug für alle.

    !!! warning "Es handelt mit echtem Geld"
        Fang mit einem kleinen `AMOUNT` an und wähle `LOW`, `HIGH` und `STEP` passend zum Preis deines Marktes.

    ```lua title="grid.lua"
    local ITEM = "minecraft:diamond"
    local LOW, HIGH, STEP = 80, 120, 5  -- one price level every 5, from 80 to 120
    local AMOUNT = 1                    -- items per order

    local market = peripheral.find("market_interface")
    if not market then error("No Market Interface next to this computer", 0) end

    local accounts, err = market.accounts()
    if not accounts or not accounts[1] then
      error(err or "No account to trade with", 0)
    end
    local account = accounts[1].nr

    local open = {}  -- order number -> { side = "buy" or "sell", level = price }

    local function place(side, level)
      if level < LOW or level > HIGH then return end
      local amount = side == "buy" and AMOUNT or -AMOUNT
      local id, e = market.limit(account, ITEM, amount, level)
      if id then
        open[id] = { side = side, level = level }
        print("Placed " .. side .. " at " .. level)
      else
        print(side .. " at " .. level .. " refused: " .. e)
      end
    end

    -- Start: a buy order on every level below the current price.
    local price, perr = market.price(ITEM)
    if not price then error(perr, 0) end
    for level = LOW, HIGH, STEP do
      if level < price then place("buy", level) end
    end

    local function run()
      while true do
        sleep(10)
        local rows, e = market.orders(account)
        if not rows then
          print("Orders: " .. e)
        else
          local still = {}
          for _, o in ipairs(rows) do still[o.id] = true end
          local done = {}
          for id, o in pairs(open) do
            if not still[id] then done[#done + 1] = id end
          end
          for _, id in ipairs(done) do
            local o = open[id]
            open[id] = nil
            if o.side == "buy" then
              print("Bought at " .. o.level)
              place("sell", o.level + STEP)
            else
              print("Sold at " .. o.level)
              place("buy", o.level - STEP)
            end
          end
        end
      end
    end

    -- Ctrl+T stops the script: cancel our open orders on the way out.
    local ok, e = pcall(run)
    for id in pairs(open) do market.cancel(id) end
    print("Stopped, open orders cancelled")
    if not ok and e ~= "Terminated" then error(e, 0) end
    ```

    <figure markdown="span">
      ![Kerzendiagramm: Gestrichelte Linien zeigen die offenen Kauf- und Verkaufsorders des Bots. Jedes Mal, wenn der Preis eine Kauforder kreuzt, wird sie ausgeführt und eine Stufe höher erscheint eine Verkaufsorder](../assets/images/stockmarket/grid-bot-de.gif){ width="800" .own-size }
      <figcaption>Was der Grid-Bot auf derselben erfundenen Preiskurve tut: gestrichelte Linien sind seine offenen Orders, Dreiecke die ausgeführten.</figcaption>
    </figure>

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
