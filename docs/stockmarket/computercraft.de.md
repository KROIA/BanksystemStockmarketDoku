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

| Methode | Beispiel | Was sie tut |
|---|---|---|
| `accounts()` | `local list = market.accounts()` | Listet die Konten, mit denen der Computer handeln kann. `type` ist `"personal"`, `"company"` oder `"shared"`. |
| `list()` | `local markets = market.list()` | Listet alle Märkte. `id` ist die Bank-Item-Nummer, `item` der Item-Name, `label` der Name, den das Spiel zeigt, `price` der aktuelle Preis. `open` ist `true`, wenn der Markt gerade Orders annimmt: Er ist innerhalb seiner Handelszeiten und nicht von einem Admin pausiert (**In Wartung**). |
| `price(item)` | `local price = market.price("minecraft:diamond")` | Gibt den aktuellen Preis des Marktes von `item`. |
| `buy(account, item, amount)` | `market.buy(12, "minecraft:diamond", 5)` | Kauft `amount` von `item` für das Konto mit der Nummer `account` mit einer Market-Order. Eine Market-Order kauft sofort zu den besten angebotenen Preisen. Gibt `true`, sobald die Order angenommen ist. |
| `sell(account, item, amount)` | `market.sell(12, "minecraft:diamond", 5)` | Verkauft `amount` von `item` aus dem Konto `account` mit einer Market-Order. Gibt `true`, sobald die Order angenommen ist. |
| `limit(account, item, amount, price)` | `local orderID = market.limit(12, "minecraft:diamond", 5, 150.5)` | Setzt eine Limit-Order für das Konto `account`. Ein positiver `amount` kauft, ein negativer `amount` verkauft. Sie wird zu `price` oder besser ausgeführt und wartet bis dahin im Orderbuch. Gibt die Nummer der Order. |
| `bookVolume(item, price [, endPrice])` | `local depth = market.bookVolume("minecraft:diamond", 90, 110)` | Gibt das Volumen im Orderbuch bei `price`, oder summiert über den Bereich von `price` bis `endPrice`, beide Enden eingeschlossen, in beliebiger Reihenfolge. Das Ergebnis ist immer positiv: Kauf- und Verkaufsseite werden addiert. Es ist dasselbe Orderbuch wie auf dem Orderbuch-Bildschirm, also mit der erzeugten (virtuellen) Tiefe. Über einen weiten Bereich wird der erzeugte Teil abgetastet, die Summe ist dann ungefähr; Spieler-Orders sind exakt. |
| `volume(item, startTime, endTime)` | `local vol, from, to = market.volume("minecraft:diamond", os.epoch("utc") - 86400000, os.epoch("utc"))` | Gibt das gehandelte Volumen zwischen zwei Zeiten in Millisekunden, wie `os.epoch("utc")`, in beliebiger Reihenfolge. Der Bereich wird auf ganze Kerzen erweitert: Der Start wird abgerundet, das Ende aufgerundet, sodass seine Kerze dabei ist. Gibt `volume, fromTime, toTime`; `toTime` ist das Ende (exklusiv) der letzten Kerze. Ein Bereich über der Kerzengrenze des Servers (standardmäßig 4096) wird abgelehnt. |
| `orders(account)` | `local open = market.orders(12)` | Listet die offenen Limit-Orders des Kontos `account`. `type` ist `"buy"` oder `"sell"`, `amount` die Größe der Order, `filled` wie viel schon erledigt ist. |
| `cancel(orderID)` | `market.cancel(1042)` | Storniert eine offene Limit-Order des Besitzers über ihre Nummer. Gibt `true`, wenn sie storniert wurde. |

</div>

Mengen und Preise müssen größer als 0 sein. `buy` und `sell` nehmen immer eine positive Menge.

Zum Beispiel das gehandelte Volumen der letzten 24 Stunden und das Kauf- und Verkaufsvolumen innerhalb von 5 % um den aktuellen Preis:

```lua
local item = "minecraft:diamond"
local now = os.epoch("utc")
local traded = market.volume(item, now - 24 * 3600 * 1000, now)

local price = market.price(item)
local depth = market.bookVolume(item, price * 0.95, price * 1.05)
print(traded, depth)
```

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
| `invalid time` | `volume`: Eine Zeit ist negativ oder keine Zahl. |
| `time range too long` | `volume`: Der Bereich umfasst mehr Kerzen, als der Server in einer Antwort liefert (standardmäßig 4096). Frage einen kürzeren Bereich ab. |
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

## Stockmarket-Anzeige { #market-display }

Die [Stockmarket-Anzeige](display-block.md) ist ein Wandbildschirm mit einem Live-Preisdiagramm. Mit CC: Tweaked ist sie auch ein Peripheriegerät: Ein Computer kann den Markt wählen, das Diagramm bewegen und eigene Linien, Markierungen und Text darüber zeichnen. Du findest sie mit `peripheral.find("market_display")`. Das Rezept steht auf [Blöcke und Rezepte](blocks-and-recipes.md).

Stelle den Computer neben **irgendeinen** Block eines Bildschirms. Der ganze Bildschirm ist ein einziges Peripheriegerät, egal aus wie vielen Blöcken er besteht. Eine Anzeige hat keinen Besitzer: Jeder Computer daneben kann sie steuern. Die Einstellung ComputerCraft-Integration wird bei jedem Aufruf geprüft.

### Wählen, was sie zeigt { #choosing-what-it-shows }

Die Funktionen tun, was ein Spieler an der Anzeige tut: den Markt wählen, ein zweites Item für ein Item/Item-Diagramm wählen und das Diagramm zoomen und verschieben. Ein Skript kann das auch, nachdem **Apply** schon benutzt wurde, was ein Spieler nicht kann.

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

| Methode | Beispiel | Was sie tut |
|---|---|---|
| `getMarket()` | `local info = display.getMarket()` | Gibt eine Tabelle mit dem gezeigten Markt: `item` ist der Item-Name und `id` die Bank-Item-Nummer. `pairItem` und `pairId` sind das zweite Item eines Item/Item-Diagramms. `autoScale` sagt, ob sich die Preisachse selbst anpasst. `item`, `id`, `pairItem` und `pairId` fehlen, solange es nichts zu zeigen gibt. |
| `setMarket(item)` | `display.setMarket("minecraft:diamond")` | Zeigt den Markt von `item`. Das ist das Item **I want** des Fensters Configure Display. Das zweite Item bleibt. Das Diagramm kehrt zu seiner eigenen Ansicht zurück, rufe also danach `setView` auf. Gibt `true`. |
| `setPair(item, pairItem)` | `display.setPair("minecraft:diamond", "minecraft:gold_ingot")` | Zeigt ein Item/Item-Diagramm mit einem Aufruf: `item` ist das Item **I want**, `pairItem` das Item **I have** des Fensters Configure Display. Das Diagramm zeigt den Preis von `item` in `pairItem`. Wie bei `setMarket` kehrt das Diagramm zu seiner eigenen Ansicht zurück. Gibt `true`. |
| `clearPair()` | `display.clearPair()` | Zurück zu einem normalen Preisdiagramm. Braucht zuerst einen Markt. Gibt `true`. |
| `setAutoScale(on)` | `display.setAutoScale(false)` | `true`: Die Preisachse passt sich den sichtbaren Kerzen an. `false`: Sie bleibt, wo `setView` sie hingesetzt hat. Gibt `true`. |
| `setView(candles, back, minPrice, maxPrice [, timeframeMs])` | `display.setView(60, 0, 80, 120, 60000)` | Zeigt `candles` Kerzen, deren neueste `back` Kerzen vor der letzten liegt, zwischen den Preisen `minPrice` und `maxPrice`. `back = 0` endet an der letzten Kerze. `timeframeMs` ist die Länge einer Kerze in Millisekunden, zum Beispiel `60000` für eine Minute. Ohne sie behält das Diagramm seinen Zeitraum. Eine Länge, die das Diagramm nicht anbietet, fällt auf seine erste zurück. Gibt `true`. |
| `getView()` | `local view = display.getView()` | Gibt die Ansicht als Tabelle mit `candles`, `back`, `minPrice`, `maxPrice`, `timeframeMs` (wenn gesetzt) und `autoScale`. Gibt nichts, solange keine Ansicht gesetzt wurde: Das Diagramm passt sich dann selbst an. |

</div>

Schalte `setAutoScale` vor `setView` aus, wenn der Preisbereich so bleiben soll, wie du ihn gesetzt hast.

### Zeichnen { #drawing }

Die Zeichenfunktionen sind bei jeder Anzeige gleich, darum haben sie [eine eigene Seite](../computercraft-drawing.md): Linien, Rechtecke, Punkte und Text in Pixeln der Anzeige oder im Diagramm in Zeit und Preis. Der Chart-Raum macht eine Anzeige für Handelsskripte nützlich: Eine Linie bei `y = 90` bleibt beim Preis 90, wenn sich das Diagramm bewegt. Zeichnen gehorcht den beiden [Grenzen](../computercraft-drawing.md#limits) auf dieser Seite und der Einstellung **ComputerCraft-Integration** von BankSystem. Ein gleitender Durchschnitt lässt sich zum Beispiel mit `drawLineSeries` im Chart-Raum ins Diagramm zeichnen: siehe das [Beispiel](../computercraft-drawing.md#example).

### Meldungen der Stockmarket-Anzeige { #market-display-messages }

Außer den Meldungen von [Display-Zeichnen](../computercraft-drawing.md#messages) antworten die Funktionen:

| Text | Was es bedeutet |
|---|---|
| `unknown item X` | Kein Item hat diesen Namen oder diese Nummer. |
| `no market for X` | Das Item gibt es, aber es hat keinen Markt, zum Beispiel Geld. |
| `no market set` | `clearPair`, bevor die Anzeige einen Markt zeigt. |
| `pair item must differ from the market item` | `setPair` zweimal mit demselben Item. |
| `candles must be at least 5` | `setView` mit weniger als 5 Kerzen. |
| `back must be 0 or more` | `setView` mit einem negativen `back`. |
| `price range must be 0 <= minPrice < maxPrice` | `setView` mit einem Preisbereich, den das Diagramm nicht zeigen kann. |
| `timeframe must be positive` | `setView` mit einem `timeframeMs` von 0 oder weniger. |
| `disabled on this server` | Ein Admin hat die Integration ausgeschaltet. |
| `internal error` | Etwas Unerwartetes ist passiert. Das Server-Log hat Details. |

??? example "Einen Markt zeigen und einen Preis markieren"

    Zeigt einen Markt mit den letzten 60 Ein-Minuten-Kerzen und zeichnet bei einem Preis eine grüne Linie mit Beschriftung. Starte es so: `showmarket minecraft:diamond 100`. Die Trading-Bots unten bauen darauf auf.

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

??? example "Ein Item/Item-Diagramm zeigen"

    Zeigt den Preis eines Items in einem anderen Item, zum Beispiel Diamanten in Smaragden, mit einer Preisachse, die sich selbst anpasst. Starte es so: `showpair minecraft:diamond minecraft:emerald`.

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

## Trading-Bots { #trading-bots }

Diese Skripte laufen von allein und handeln für dich, solange der Computer an ist. Lies die Warnung in jedem, bevor du es startest.

??? example "Ein einfacher Auto-Trader"

    Dieses Skript prüft alle 10 Sekunden einen Preis. Wenn es nichts hält und der Preis unter `BUY_BELOW` liegt, kauft es einmal `AMOUNT` Items. Die hält es, bis der Preis über `SELL_ABOVE` liegt, verkauft sie und fängt von vorn an. In den Einstellungen des Computers merkt es sich, ob es Items hält, damit es nach einem Neustart nicht zweimal kauft. Es nutzt dein erstes Konto, mit dem du handeln kannst.

    Es braucht außerdem eine [Stockmarket-Anzeige](#market-display) neben dem Computer. Die Anzeige zeigt das Diagramm des Marktes mit den beiden Preisen als Linien, einem grünen Dreieck nach oben für jeden Kauf und einem roten nach unten für jeden Verkauf sowie einem Kasten mit dem Preis und dem, was der Bot gerade tut. Starte es so: `displaytrader minecraft:diamond 90 110` (Item, kaufen unter, verkaufen über).

    !!! warning "Es handelt mit echtem Geld"
        Das Skript gibt Geld und Items deines Kontos aus. Fang mit einem kleinen `AMOUNT` an und mit einem Markt, bei dem du einen Verlust verkraftest. Stoppe es mit **Strg+T**.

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
      ![Kerzendiagramm: Der Preis schwankt zwischen 75 und 130. Der Bot kauft jedes Mal einmal, wenn der Preis unter 90 fällt, hält, und verkauft einmal, wenn er über 110 steigt](../assets/images/stockmarket/trader-bot-de.gif){ width="800" .own-size }
      <figcaption>Was der Trader auf einer erfundenen Preiskurve tut: blaue Dreiecke sind Käufe, orange Verkäufe.</figcaption>
    </figure>

??? example "Ein Grid-Trading-Bot"

    Ein Grid-Bot verteilt Limit-Orders über einen Preisbereich, das Gitter (Grid). Dieser hat 9 Stufen im Abstand von 5 und beginnt mit dem Gitter um den Marktpreis zentriert. Er setzt eine Kauforder auf jeder Stufe unter dem aktuellen Preis. Wird eine Kauforder ausgeführt, setzt er eine Verkaufsorder eine Stufe höher. Wird diese ausgeführt, setzt er die Kauforder wieder. So bringt jede Runde die Stufe, 5 pro Item, solange der Preis innerhalb des Gitters auf und ab geht.

    Einmal pro Stunde verschiebt der Bot das Gitter in ganzen Schritten zum Preis, so folgt er einem Trend. Er storniert seine Kauforders und setzt sie auf dem neuen Gitter neu. Seine Verkaufsorders bleiben, wo sie sind, damit Items, die er schon gekauft hat, weiter mit Gewinn verkauft werden, auch wenn diese Verkaufsorder jetzt außerhalb des Gitters liegt.

    Der Bot prüft seine Orders alle 10 Sekunden. Eine Order, die aus `orders` verschwunden ist, gilt als ausgeführt, also storniere die Orders des Bots nicht von Hand, solange er läuft. **Strg+T** stoppt ihn, storniert seine offenen Orders und leert die Anzeige. Die Kauforders sperren ihr Geld im Konto, bis sie ausgeführt sind, also braucht das Konto genug für alle.

    Es braucht außerdem eine [Stockmarket-Anzeige](#market-display) neben dem Computer. Die Anzeige zeigt das Gitter als eine Linie pro Stufe: grün für eine offene Kauforder, rot für eine offene Verkaufsorder, grau für eine Stufe ohne Order. Jeder ausgeführte Kauf bekommt ein grünes Dreieck nach oben, jeder ausgeführte Verkauf ein rotes nach unten. Ein Kasten zeigt den Preis, die offenen Orders und was die Runden eingebracht haben. Starte es so: `displaygrid minecraft:diamond 5 9` (Item, Schritt, Anzahl der Stufen).

    !!! warning "Es handelt mit echtem Geld"
        Fang mit einem kleinen `AMOUNT` an und wähle `STEP` passend zum Preis deines Marktes.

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
- [Display-Zeichnen](../computercraft-drawing.md): die Zeichenfunktionen der Stockmarket-Anzeige und der Bank Anzeige.
- [Stockmarket-Anzeige](display-block.md): einen Bildschirm bauen und von Hand einrichten.
- [Bank-Interface](../banksystem/computercraft.md): Kontostände lesen und Items von einem Computer aus bewegen.
