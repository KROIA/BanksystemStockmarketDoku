---
title: "Display-Zeichnen"
description: "Zeichne Linien, Rechtecke, Punkte und Text auf eine Bank Anzeige oder Stockmarket-Anzeige von einem CC: Tweaked-Computer aus: die Zeichenfunktionen, die beide Anzeigen teilen."
tags: ["ComputerCraft", "CC Tweaked", "Lua", "Bank Anzeige", "Stockmarket-Anzeige", "Zeichnen"]
---

# Display-Zeichnen { #display-drawing }

Ein Computer kann auf eine [Bank Anzeige](banksystem/computercraft.md#bank-display) und auf eine [Stockmarket-Anzeige](stockmarket/computercraft.md#market-display) zeichnen: Linien, Rechtecke, Punkte und Text, über dem, was die Anzeige zeigt. Beide Anzeigen haben dieselben Zeichenfunktionen, die hier stehen. Die Funktionen, die nur eine von ihnen hat, stehen auf ihrer eigenen Seite.

Neu bei Computern? Lies zuerst [Computer und Lua](computercraft.md).

## So funktioniert das Zeichnen { #how-drawing-works }

Du sammelst Zeichenaufrufe und zeigst sie dann alle auf einmal:

1. Rufe `drawLine`, `drawRect`, `drawPoint` und `drawText` so oft auf, wie du willst. Noch erscheint nichts.
2. Rufe `render()` auf. Die Anzeige zeigt jetzt genau die gesammelten Aufrufe, und die Liste ist wieder leer. Die Zeichnung bleibt bis zum nächsten `render()`.

Jedes `render()` **ersetzt** die Zeichnung auf der Anzeige. Um eine Sache zu ändern, sammle alle Aufrufe neu. Ein `render()` ohne Zeichenaufrufe löscht die Zeichnung.

Alle Spieler in der Nähe der Anzeige sehen die Zeichnung. Sie liegt über dem eigenen Inhalt der Anzeige.

### Zwei Koordinatenräume { #two-coordinate-spaces }

Jede Zeichenfunktion nimmt als letztes Argument optional den **Raum** (space):

| Raum | x und y bedeuten | Nutze ihn für |
|---|---|---|
| `"canvas"` (Standard) | Pixel der Anzeige. `0, 0` ist die linke obere Ecke. `getCanvasSize()` gibt Breite und Höhe. | Beschriftungen, Kästen, alles, was fest auf dem Bildschirm steht. |
| `"chart"` | `x` ist eine Zeit als Epoch-Millisekunden, zum Beispiel `os.epoch("utc")`. `y` ist ein Wert auf der Wertachse des Diagramms: ein Preis bei einer Stockmarket-Anzeige, ein Kontostand im Verlaufsdiagramm einer Bank Anzeige. | Linien und Markierungen, die zum Diagramm gehören, etwa eine Preisstufe oder ein Handel. |

Zeichnungen im Chart-Raum folgen dem Diagramm, wenn es sich bewegt oder zoomt, und werden am Rand der Zeichenfläche abgeschnitten. Sie erscheinen nur, solange die Anzeige ein Diagramm zeigt: Eine Bank Anzeige in der Kontoübersicht hat keins, also werden ihre Chart-Aufrufe übersprungen. Sie werden auch übersprungen, solange das Diagramm noch keine Daten hat.

### Farben { #colours }

Eine Farbe ist eine ganze Zahl. `0xRRGGBB` ist deckend, zum Beispiel `0xFF5555` für Rot. Über `0xFFFFFF` ist das erste Byte die Deckkraft: `0x80000000` ist Schwarz bei halber Deckkraft. Jede andere Zahl wird abgelehnt.

## Funktionen { #functions }

Die Zeichenfunktionen sind Methoden des Peripheriegeräts der Anzeige: `peripheral.find("bank_display")` oder `peripheral.find("market_display")`. Rufe sie mit einem Punkt auf, zum Beispiel `display.drawLine(0, 0, 50, 50, 0xFF5555)`.

```cpp title="Drawing functions of both displays"
// space: "canvas" (default) or "chart".
// A refused call returns nil and an error text instead (see Messages).
// A missing argument or one of the wrong type is a Lua error.
class display {
public:
    string getId();
    int, int getCanvasSize();                        // width, height
    bool drawLine(double x1, double y1, double x2, double y2, int color, string space = "canvas");
    bool drawRect(double x, double y, double w, double h, int color, bool filled = false, string space = "canvas");
    bool drawPoint(double x, double y, int color, string space = "canvas");
    bool drawText(double x, double y, string text, int color, string space = "canvas");
    bool render();
};
```

<div class="lua-api" markdown>

| Methode | Beispiel | Was sie tut |
|---|---|---|
| `getId()` | `local id = display.getId()` | Gibt die Position der Anzeige als Text, `"x,y,z"`. Jeder Block eines Bildschirms gibt denselben Text, so kannst du Anzeigen unterscheiden. |
| `getCanvasSize()` | `local w, h = display.getCanvasSize()` | Gibt zwei Zahlen: Breite und Höhe der Zeichenfläche in Pixeln. |
| `drawLine(x1, y1, x2, y2, color [, space])` | `display.drawLine(0, 0, 50, 50, 0xFF5555)` | Sammelt eine Linie vom ersten zum zweiten Punkt. |
| `drawRect(x, y, w, h, color [, filled [, space]])` | `display.drawRect(10, 10, 40, 20, 0x55FF55, true)` | Sammelt ein Rechteck von `x, y` bis `x + w, y + h`. `filled` ist standardmäßig `false` und zeichnet nur den Rand. `w` und `h` dürfen negativ sein. Im Chart-Raum ist `w` eine Zeit in Millisekunden und `h` ein Wert. |
| `drawPoint(x, y, color [, space])` | `display.drawPoint(25, 30, 0xFFFF55)` | Sammelt ein kleines Quadrat von 2 mal 2 Pixeln um die Position. |
| `drawText(x, y, text, color [, space])` | `display.drawText(5, 5, "Hello", 0xFFFFFF)` | Sammelt `text` mit der linken oberen Ecke an der Position. Der Text hat höchstens 64 Zeichen. |
| `render()` | `display.render()` | Zeigt die gesammelten Aufrufe und leert die Liste. |

</div>

Weil die Zeichenaufrufe nur sammeln, kann ein Skript Hunderte davon auf einmal machen, ohne zu warten. Nur `render()` erreicht das Spiel.

## Grenzen { #limits }

Zwei Servereinstellungen begrenzen das Zeichnen. Ein Admin ändert sie unter **Integrations** in den [BankSystem-Einstellungen](admin/banksystem/settings.md#integrations).

| Einstellung | Standard | Bereich | Was sie begrenzt |
|---|---|---|---|
| **Display draw calls per frame** (`DISPLAY_MAX_DRAW_CALLS`) | `256` | 1 bis 8192 | Wie viele Zeichenaufrufe du zwischen zwei `render()`-Aufrufen sammeln kannst. |
| **Display render() calls per second** (`DISPLAY_MAX_RENDERS_PER_SECOND`) | `5` | 1 bis 60 | Wie oft du `render()` auf einer Anzeige aufrufen kannst. |

Ein abgelehntes `render()` behält deine gesammelten Aufrufe, du kannst es also einen Moment später noch einmal versuchen.

### Meldungen { #messages }

Wird ein Aufruf abgelehnt, bekommst du `nil` und einen dieser Texte:

| Text | Was es bedeutet |
|---|---|
| `too many draw calls (max N)` | Du hast mehr Aufrufe gesammelt, als die Grenze erlaubt. Rufe `render()` auf, oder zeichne weniger. |
| `render() called too often (max N per second)` | Die Render-Grenze ist aufgebraucht. Warte einen Moment. |
| `space must be "canvas" or "chart"` | Das Argument `space` ist etwas anderes. |
| `color must be a whole number from 0 to 0xFFFFFFFF (0xRRGGBB or 0xAARRGGBB)` | Die Farbe ist keine gültige Zahl. |
| `x must be a finite number` (auch `y`, `x1`, `w` und so weiter) | Eine Koordinate ist keine brauchbare Zahl. |
| `text must be a string` | `drawText` hat keinen Text bekommen. |
| `text too long (max 64 characters)` | Der Text ist länger als 64 Zeichen. |
| `disabled on this server` | Ein Admin hat die ComputerCraft-Integration ausgeschaltet. |

## Beispiel { #example }

??? example "Eine Linie, ein Kasten und eine Beschriftung"

    Zeichnet eine rote Linie quer über die Anzeige und einen Kasten mit Beschriftung und zeigt sie dann. Starte es mit einer Anzeige neben dem Computer. Nutze in der ersten Zeile `bank_display` oder `market_display`.

    ```lua title="drawdemo.lua"
    local display = peripheral.find("market_display")
    if not display then error("No display next to this computer", 0) end

    local w, h = display.getCanvasSize()

    display.drawLine(0, 0, w, h, 0xFF5555)
    display.drawRect(4, 4, 90, 24, 0x80000000, true)   -- half transparent black
    display.drawRect(4, 4, 90, 24, 0xFFFFFF)           -- white outline
    display.drawText(8, 12, "Hello display", 0xFFFF55)

    local ok, err = display.render()
    if not ok then print("render: " .. err) end
    ```

    Um die Zeichnung wieder zu entfernen, rufe `display.render()` auf, ohne vorher etwas zu zeichnen.

## Verwandte Seiten { #related-pages }

- [Bank Anzeige](banksystem/computercraft.md#bank-display): die Funktionen der Bank Anzeige.
- [Stockmarket-Anzeige](stockmarket/computercraft.md#market-display): die Funktionen der Stockmarket-Anzeige.
- [Computer und Lua](computercraft.md): einen Computer aufstellen und dein erstes Programm starten.
