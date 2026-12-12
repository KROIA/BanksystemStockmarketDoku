---
title: "Bank-Interface"
description: "Nutze deine Bankkonten von einem CC: Tweaked-Computer aus mit dem Bank-Interface: Kontostände lesen, einzahlen, abheben und überweisen in Lua."
tags: ["ComputerCraft", "CC Tweaked", "Lua", "Bank-Interface"]
---

# Bank-Interface { #bank-interface }

Das **Bank-Interface** verbindet einen CC: Tweaked-Computer mit deinen Bankkonten. Ein Lua-Programm auf dem Computer kann deine Konten auflisten, Kontostände lesen, Items einzahlen und abheben und Items oder Geld zwischen Konten überweisen.

Neu bei Computern? Lies zuerst [Computer und Lua](../computercraft.md). Dort steht, wie du einen Computer aufstellst, ein Programm schreibst und den Block findest.

<figure markdown="span">
  ![Eine Truhe füllt über einen Trichter das Bank-Interface, ein zweiter Trichter darunter füllt eine Truhe, daneben steht ein erweiterter Computer](../assets/images/banksystem/bank-interface-setup.png){ width="600" }
</figure>

## Bevor du anfängst { #before-you-start }

- **CC: Tweaked** muss installiert sein. Ohne es kannst du den Block weder herstellen noch nutzen. Für Minecraft 1.21.2, 1.21.3, 1.21.5, 1.21.6, 1.21.9 und 1.21.10 gibt es kein CC: Tweaked, deshalb enthält die Mod für diese Versionen den Block gar nicht.
- Ein Server-Admin kann den Block mit der Einstellung **ComputerCraft-Integration** ausschalten. Dann antwortet jeder Aufruf `nil, "disabled on this server"`.

## Rezept { #recipe }

<figure markdown="span">
  ![Der Block Bank-Interface](../assets/images/banksystem/bank-interface-block.png){ width="160" .own-size }
</figure>

Ein **Bank-Interface** stellst du aus diesen Items her:

| | Links | Mitte | Rechts |
|---|---|---|---|
| **Oben** | Eisenklumpen | Metall Gehäuse Block | Eisenklumpen |
| **Mitte** | Bank Sender Modul | Trichter | Bank Empfänger Modul |
| **Unten** | Eisenklumpen | Print Platine | Eisenklumpen |

Die Teile stehen unter [Blöcke und Rezepte](blocks-and-recipes.md).

<figure markdown="span">
  ![Rezept: Metall Gehäuse Block oben, ein Bank Sender Modul, ein Trichter und ein Bank Empfänger Modul in der Mittelreihe, eine Print Platine darunter und Eisenklumpen in den Ecken ergeben ein Bank-Interface](../assets/images/banksystem/recipe-bank-interface-block.png){ width="350" }
</figure>

## Mit wessen Konten der Computer arbeitet { #whose-accounts-the-computer-uses }

Der Spieler, der den Block aufstellt, ist sein **Besitzer**. Jeder Aufruf arbeitet mit den Rechten des Besitzers, auch wenn der Besitzer offline ist:

- Der Computer kann jedes Konto nutzen, bei dem der Besitzer Mitglied ist: das persönliche Konto, gemeinsame Konten und Unternehmenskonten.
- **Lesen** (`accounts`, `balance`, `balances`) braucht Mitgliedschaft. **Einzahlen** braucht **Erlaubt einzuzahlen** auf dem Konto. **Abheben und Überweisen** brauchen **Erlaubt abzuheben** auf dem Quellkonto. Siehe [Bankkonten](bank-accounts.md).
- Die Rechte werden bei jedem Aufruf geprüft. Verliert der Besitzer ein Recht, wird der Aufruf ab dann abgelehnt.
- Ein gesperrtes Konto lehnt Einzahlungen, Abhebungen und Überweisungen ab.
- Ein anderer Spieler, der den Block aufstellt, wird sein Besitzer. Ein Block, der ohne Spieler aufgestellt wurde, hat keinen Besitzer und lehnt jeden Aufruf ab.

Das Transaktionsbuch erfasst, was der Block tut, als Aktionen seines Besitzers, mit dem Vermerk *computer interface*.

## Items rein und raus { #items-in-and-out }

Der Block hat zwei Item-Puffer mit je 27 Plätzen und kein Fenster. Nutze Trichter oder Rohre an jeder Seite:

- **Eingangspuffer:** Items, die hineinkommen, warten auf die Einzahlung. `deposit` schiebt sie auf ein Konto. Items, die die Bank nicht einlagern kann, wandern in den Ausgangspuffer.
- **Ausgangspuffer:** `withdraw` legt Items hierher. Ein Trichter oder Rohr holt sie heraus.

Von Hand kannst du keine Items hineinlegen. Items in den Puffern fallen heraus, wenn du den Block abbaust. Überweisungen nutzen die Puffer nicht.

## Item-Namen { #item-names }

Funktionen, die ein Item annehmen, akzeptieren eine von drei Formen:

| Form | Beispiel | Bedeutung |
|---|---|---|
| Item-Name | `"minecraft:diamond"` | Das Item ohne Zusatzdaten. |
| `"money"` | `"money"` | Die Währung. Beträge sind in Währungseinheiten, zum Beispiel 12.5. |
| Nummer | `1234` | Eine Bank-Item-Nummer aus `items`. Nutze sie für Varianten, etwa ein verzaubertes Buch mit einer bestimmten Verzauberung. |

Passt der Name nur auf Varianten mit Zusatzdaten, antwortet der Aufruf `several items are named <name>, use a number from items("<name>")`. Führe `items` aus, um die Nummer zu finden.

## Funktionen { #functions }

`peripheral.find("bank_interface")` gibt dir ein Objekt vom Typ **bank_interface**. Das sind seine Methoden, geschrieben wie eine Deklaration in C++ oder Java: was jede zurückgibt, ihr Name und was sie nimmt. Du rufst sie mit einem Punkt auf, zum Beispiel `bank.balance(12, "minecraft:diamond")`.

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

Lua selbst kennt nur Zahlen, Strings, `true`/`false` und Tabellen. Die Typen sagen dir, was eine Methode davon will:

- `int` und `double` sind Zahlen. `int` ist eine ganze Zahl, `double` darf Nachkommastellen haben.
- `Balance[]` ist eine Lua-Liste, eine ab 1 nummerierte Tabelle. Geh sie mit `ipairs` durch.
- `Balance` und die anderen Structs sind Tabellen mit diesen Feldern, zum Beispiel `bank.balances(12)[1].label`.

Die Kontonummer ist immer das erste Argument. Beträge haben die Einheiten, die du im Spiel siehst: Items, oder Währungseinheiten bei Geld.

<div class="lua-api" markdown>

| Methode | Beispiel | Was sie tut |
|---|---|---|
| `accounts()` | `local list = bank.accounts()` | Listet die Konten, die der Besitzer nutzen kann. `type` ist `"personal"`, `"company"` oder `"shared"`. |
| `items(search)` | `local found = bank.items("diamond")` | Listet jedes Bank-Item, dessen Name den Text `search` enthält. `id` ist die Bank-Item-Nummer, `item` der Item-Name, `label` der Name im Spiel, `tooltip` eine Liste der Tooltip-Zeilen. |
| `balance(account, item)` | `local n = bank.balance(12, "minecraft:diamond")` | Gibt den Kontostand von `item` im Konto `account`. `0`, wenn das Konto keins hält. |
| `balances(account)` | `local all = bank.balances(12)` | Listet jedes Item im Konto `account` mit seinem Kontostand. |
| `deposit(account [, item [, amount]])` | `local credited = bank.deposit(12, "minecraft:diamond", 64)` | Schiebt Items aus dem Eingangspuffer auf das Konto `account` und gibt den gutgeschriebenen Betrag. Ohne `item` schiebt es alles. Mit `item` nur dieses Item. `amount` begrenzt die Anzahl. |
| `withdraw(account, item, amount)` | `local moved = bank.withdraw(12, "minecraft:diamond", 16)` | Legt `amount` von `item` aus dem Konto `account` in den Ausgangspuffer und gibt die Anzahl der bewegten Items. Es nimmt nur, was in den Puffer passt. Geld kommt als Geld-Items heraus. |
| `transfer(from, to, item, amount)` | `bank.transfer(12, 7, "money", 12.5)` | Verschiebt `amount` von `item` innerhalb der Bank von Konto `from` auf Konto `to`. `to` kann jedes bestehende Konto sein. Gibt `true`. |

</div>

`deposit` und `withdraw` zählen ganze Items, darum muss `amount` eine ganze Zahl ab 1 sein. `transfer` akzeptiert auch Bruchteile, zum Beispiel `0.5` einer Währungseinheit.

### Meldungen { #messages }

Wird ein Aufruf abgelehnt, bekommst du `nil` und einen dieser Texte:

| Text | Was es bedeutet |
|---|---|
| `no access to account N` | Das Konto gibt es nicht, oder der Besitzer ist kein Mitglied. Beides sieht absichtlich gleich aus. |
| `no permission to deposit on account N` | Dem Besitzer fehlt **Erlaubt einzuzahlen**. |
| `no permission to withdraw on account N` | Dem Besitzer fehlt **Erlaubt abzuheben**. |
| `account N is frozen` | Ein Admin hat das Konto gesperrt. |
| `account N not found` | Das Ziel von `transfer` gibt es nicht. |
| `account N cannot hold this item` | Das Ziel von `transfer` kann dieses Item nicht aufnehmen. |
| `not enough funds` | Das Quellkonto hält weniger als den Betrag. |
| `cannot transfer to the same account` | `from` und `to` sind gleich. |
| `amount must be positive` | Der Betrag von `transfer` ist null oder negativ. |
| `amount must be a whole number of at least 1` | Der Betrag von `deposit` oder `withdraw` ist keine ganze Zahl. |
| `amount too large` | Der Betrag von `withdraw` ist mehr, als ein Aufruf bewegen kann. |
| `unknown item X` | Kein Bank-Item hat diesen Namen oder diese Nummer. |
| `search text must not be empty` | `items("")`. |
| `no connection to the bank master` | Auf einem Slave-Server ist die Verbindung zum Master unterbrochen. |
| `disabled on this server` | Ein Admin hat die Integration ausgeschaltet. |
| `no owner` | Der Block wurde ohne Spieler aufgestellt. |
| `internal error` | Etwas Unerwartetes ist passiert. Das Server-Log hat Details. |

## Beispielskripte { #example-scripts }

Jedes Skript beginnt gleich und bricht mit einer Meldung ab, wenn kein Block da ist:

```lua
local bank = peripheral.find("bank_interface")
if not bank then error("No Bank Interface next to this computer", 0) end
```

Speichere jedes Skript mit `edit <name>.lua`, wie unter [Computer und Lua](../computercraft.md#write-and-run-a-program) gezeigt.

??? example "Deine Konten auflisten"

    ```lua title="accounts.lua"
    local bank = peripheral.find("bank_interface")
    if not bank then error("No Bank Interface next to this computer", 0) end

    local accounts, err = bank.accounts()
    if not accounts then error(err, 0) end

    for _, a in ipairs(accounts) do
      print(a.nr, a.type, a.name)
    end
    ```

    ```text title="Ausgabe"
    > accounts
    12 personal Savings
    34 company Mining Co.
    57 shared Farm Fund
    ```

??? example "Die Kontostände eines Kontos zeigen"

    Starte es mit der Kontonummer: `balances 12`.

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

    ```text title="Ausgabe"
    > balances 12
    Dollar: 11345.5
    Diamond: 32
    Iron Ingot: 64
    Wheat: 120
    ```

??? example "Ein Item nachschlagen"

    Starte es mit einem Suchwort: `finditem diamond`. Die `id` ist die Nummer, die du statt des Item-Namens nutzen kannst.

    ```lua title="finditem.lua"
    local bank = peripheral.find("bank_interface")
    if not bank then error("No Bank Interface next to this computer", 0) end

    local rows, err = bank.items(({ ... })[1] or "")
    if not rows then error(err, 0) end

    for _, row in ipairs(rows) do
      print(row.id, row.item, row.label)
    end
    ```

    ```text title="Ausgabe"
    > finditem diamond
    17 minecraft:diamond Diamond
    18 minecraft:diamond_block Block of Diamond
    203 minecraft:diamond_sword Diamond Sword
    211 minecraft:diamond_pickaxe Diamond Pickaxe
    ```

??? example "Einzahlen, was ein Trichter liefert"

    Stelle einen Trichter auf, der im Bank-Interface endet. Starte es mit der Kontonummer: `deposit 12`. Es zahlt alles ein, was im Eingangspuffer liegt.

    ```lua title="deposit.lua"
    local bank = peripheral.find("bank_interface")
    if not bank then error("No Bank Interface next to this computer", 0) end

    local nr = tonumber(({ ... })[1])
    if not nr then error("Usage: deposit <account number>", 0) end

    local amount, err = bank.deposit(nr)
    if not amount then error(err, 0) end
    print("Deposited " .. amount)
    ```

    ```text title="Ausgabe"
    > deposit 12
    Deposited 64
    ```

    Um nur ein Item einzuzahlen, füge es hinzu: `bank.deposit(nr, "minecraft:diamond")`. Um höchstens 64 einzuzahlen: `bank.deposit(nr, "minecraft:diamond", 64)`.

??? example "Items abheben"

    Stelle einen Trichter unter den Block, damit er den Ausgangspuffer leert. Starte es so: `withdraw 12 minecraft:diamond 5`.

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

    ```text title="Ausgabe"
    > withdraw 12 minecraft:diamond 5
    Moved 5 to the output buffer
    ```

??? example "Geld überweisen"

    Starte es so: `pay 12 34 money 25.5`. Es verschiebt 25.5 Währungseinheiten von Konto 12 auf Konto 34.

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

    ```text title="Ausgabe"
    > pay 12 34 money 25.5
    Done
    ```

??? example "Kontostand auf einem Monitor"

    Stelle einen **Monitor** von CC: Tweaked neben den Computer. Starte es mit der Kontonummer: `balancemonitor 12`. Es aktualisiert alle 10 Sekunden. Stoppe es mit **Strg+T**.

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

    ```text title="Auf dem Monitor"
    Account 12
    Dollar: 11345.5
    Diamond: 32
    Iron Ingot: 64
    ```

## Wenn etwas nicht klappt { #if-something-goes-wrong }

| Was du siehst | Warum | Was du tun kannst |
|---|---|---|
| `peripheral.find` gibt `nil` zurück | Der Block berührt den Computer nicht, oder der Computer ist aus. | Stelle sie nebeneinander und klicke den Computer mit Rechts an. |
| `disabled on this server` | Ein Admin hat die ComputerCraft-Integration ausgeschaltet. | Frage den Admin. |
| `no access to account N` | Die Kontonummer stimmt nicht, oder du bist kein Mitglied. | Starte `accounts.lua` für die Nummern, die du nutzen kannst. |
| Eine Einzahlung schreibt `0` gut | Der Eingangspuffer ist leer, oder die Items sind nicht bankfähig. | Prüfe den Trichter. Beschädigte und verzauberte Items sind nicht bankfähig. Siehe [Bankkonten](bank-accounts.md). |
| `no permission to withdraw on account N` | Der Besitzer des Blocks darf nicht abheben. | Bitte den Verwalter des Kontos um das Recht, oder nutze ein anderes Konto. |

## Bank Anzeige { #bank-display }

Die [Bank Anzeige](displays.md) ist ein Wandbildschirm, der ein Konto zeigt. Mit CC: Tweaked ist sie auch ein Peripheriegerät: Ein Computer kann wählen, was die Anzeige zeigt, und eigene Linien, Kästen und Text darüber zeichnen. Du findest sie mit `peripheral.find("bank_display")`. Das Rezept steht auf [Blöcke und Rezepte](blocks-and-recipes.md).

Stelle den Computer neben **irgendeinen** Block eines Bildschirms. Der ganze Bildschirm ist ein einziges Peripheriegerät, egal aus wie vielen Blöcken er besteht. Der Spieler, der die Anzeige aufgestellt hat, ist ihr **Besitzer**, wie beim Bank-Interface.

### Wählen, was sie zeigt

Die Funktionen tun, was das Fenster **Configure Display** tut. Sie handeln mit den Rechten des Besitzers, und die Einstellung ComputerCraft-Integration wird bei jedem Aufruf geprüft.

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

| Methode | Beispiel | Was sie tut |
|---|---|---|
| `getDisplayType()` | `local kind = display.getDisplayType()` | Gibt `"overview"` (die Kontostände), `"history"` (das Kontostand-Diagramm) oder `"none"`, solange die Anzeige nicht eingerichtet ist. |
| `getAccount()` | `local nr = display.getAccount()` | Gibt die Nummer des gezeigten Kontos. Gibt nichts, solange kein Konto gesetzt ist. |
| `accounts()` | `local list = display.accounts()` | Listet die Konten, die die Anzeige zeigen kann: die, bei denen der Besitzer Mitglied ist. |
| `configure(type, account)` | `display.configure("history", 12)` | Setzt Anzeigetyp und Konto auf einmal, wie **Save** im Fenster Configure Display. `type` ist `"overview"` oder `"history"`. Der Besitzer muss Mitglied des Kontos sein. Gibt `true`. |

</div>

### Zeichnen

Die Zeichenfunktionen sind bei jeder Anzeige gleich, darum haben sie [eine eigene Seite](../computercraft-drawing.md): Linien, Rechtecke, Punkte und Text in Pixeln der Anzeige oder im Kontostand-Diagramm in Zeit und Kontostand. Zeichnen braucht keinen Besitzer. Es braucht nur die eingeschaltete ComputerCraft-Integration und gehorcht den beiden [Grenzen](../computercraft-drawing.md#limits) auf dieser Seite.

### Meldungen der Bank Anzeige { #bank-display-messages }

Außer den Meldungen des [Bank-Interface](#messages) (`no access to account N`, `no owner`, `disabled on this server`, `internal error`) und denen von [Display-Zeichnen](../computercraft-drawing.md#messages) antwortet `configure`:

| Text | Was es bedeutet |
|---|---|
| `type must be "overview" or "history"` | `type` ist etwas anderes. |

??? example "Einen Kontostand im Verlaufsdiagramm markieren"

    Zeigt den Verlauf eines Kontos und zeichnet bei einem Kontostand von 1000 eine rote Linie mit Beschriftung. Starte es mit der Kontonummer: `balancemark 12`. Neben dem Computer muss eine Anzeige stehen. Die Linie folgt dem Diagramm, wenn du es zoomst oder verschiebst.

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

## Verwandte Seiten { #related-pages }

- [Computer und Lua](../computercraft.md): einen Computer aufstellen und dein erstes Programm starten.
- [Display-Zeichnen](../computercraft-drawing.md): die Zeichenfunktionen der Bank Anzeige und der Stockmarket-Anzeige.
- [Bank Anzeige](displays.md): einen Bildschirm bauen und von Hand einrichten.
- [Automatisierung](automation.md): der Bank Upload und Bank Download Block, ohne Computer.
- [Bankkonten](bank-accounts.md): wer was auf einem Konto darf.
- [Marktschnittstelle](../stockmarket/computercraft.md): dasselbe für den Handel.
