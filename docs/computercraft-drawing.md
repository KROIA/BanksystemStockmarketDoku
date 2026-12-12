---
title: "Display drawing"
description: "Draw lines, rectangles, points and text on a Bank Display or Market Display from a CC: Tweaked computer: the drawing functions both displays share."
tags: ["ComputerCraft", "CC Tweaked", "Lua", "Bank Display", "Market Display", "Drawing"]
---

# Display drawing

A computer can draw on a [Bank Display](banksystem/computercraft.md#bank-display) and on a [Market Display](stockmarket/computercraft.md#market-display): lines, rectangles, points and text, on top of what the display shows. Both displays have the same drawing functions, listed here. The functions that only one of them has are on its own page.

New to computers? Read [Computers and Lua](computercraft.md) first.

## How drawing works

You collect draw calls, then show them all at once:

1. Call `drawLine`, `drawLineSeries`, `drawRect`, `drawPoint` and `drawText` as often as you like. Nothing appears yet.
2. Call `render()`. The display now shows exactly the calls you collected, and the list is empty again. The drawing stays until the next `render()`.

Every `render()` **replaces** the drawing on the display. To change one thing, collect all your calls again. A `render()` without any draw calls clears the drawing.

All players near the display see the drawing. It sits on top of the display's own content.

### Two coordinate spaces

Each draw function takes an optional last argument, the **space**:

| Space | x and y mean | Use it for |
|---|---|---|
| `"canvas"` (default) | Pixels of the display. `0, 0` is the top left corner. `getCanvasSize()` gives the width and height. | Labels, boxes, anything fixed on the screen. |
| `"chart"` | `x` is a time as epoch milliseconds, for example `os.epoch("utc")`. `y` is a value on the chart's value axis: a price on a Market Display, a balance on a Bank Display's history chart. | Lines and marks that belong to the chart, such as a price level or a trade. |

Chart-space drawings follow the chart when it moves or zooms, and are cut off at the edge of the plot area. They show only while the display shows a chart: a Bank Display set to the balance overview has none, so its chart-space calls are skipped. They are also skipped while the chart has no data yet.

### Colours

A colour is a whole number. `0xRRGGBB` is opaque, for example `0xFF5555` for red. Above `0xFFFFFF` the first byte is the opacity: `0x80000000` is black at half opacity. Any other number is refused.

## Functions

The drawing functions are methods of the display's peripheral: `peripheral.find("bank_display")` or `peripheral.find("market_display")`. Call them with a dot, for example `display.drawLine(0, 0, 50, 50, 0xFF5555)`.

```cpp title="Drawing functions of both displays"
// space: "canvas" (default) or "chart".
// A refused call returns nil and an error text instead (see Messages).
// A missing argument or one of the wrong type is a Lua error.
class display {
public:
    string getId();
    int, int getCanvasSize();                        // width, height
    bool drawLine(double x1, double y1, double x2, double y2, int color, string space = "canvas");
    bool drawLineSeries(table points, int color, string space = "canvas");   // points: list of {x, y}
    bool drawRect(double x, double y, double w, double h, int color, bool filled = false, string space = "canvas");
    bool drawPoint(double x, double y, int color, string space = "canvas");
    bool drawText(double x, double y, string text, int color, string space = "canvas");
    bool render();
};
```

<div class="lua-api" markdown>

| Method | Example | What it does |
|---|---|---|
| `getId()` | `local id = display.getId()` | Gives the position of the display as text, `"x,y,z"`. Every block of one screen gives the same text, so you can tell displays apart. |
| `getCanvasSize()` | `local w, h = display.getCanvasSize()` | Gives two numbers: the width and the height of the canvas in pixels. |
| `drawLine(x1, y1, x2, y2, color [, space])` | `display.drawLine(0, 0, 50, 50, 0xFF5555)` | Collects a line from the first point to the second. |
| `drawLineSeries(points, color [, space])` | `display.drawLineSeries({{0, 10}, {20, 40}, {40, 25}}, 0x55FFFF)` | Collects one connected line through a list of points. Each point is a pair `{x, y}` (or `{x = 0, y = 10}`). The whole line counts as **one** draw call, however many points it has. A missing entry, `nil`, NaN or an infinite value breaks the line and leaves a gap, for example the first values of a moving average. A point that is not a table, or a coordinate that is not a number, is an error. At most **Display points per line series** points (see Limits). In chart space the line is cut off at the edge of the plot area, like `drawLine`. |
| `drawRect(x, y, w, h, color [, filled [, space]])` | `display.drawRect(10, 10, 40, 20, 0x55FF55, true)` | Collects a rectangle from `x, y` to `x + w, y + h`. `filled` is `false` by default and draws only the outline. `w` and `h` may be negative. In chart space, `w` is a time in milliseconds and `h` a value. |
| `drawPoint(x, y, color [, space])` | `display.drawPoint(25, 30, 0xFFFF55)` | Collects a small square of 2 by 2 pixels around the position. |
| `drawText(x, y, text, color [, space])` | `display.drawText(5, 5, "Hello", 0xFFFFFF)` | Collects `text` with its top left corner at the position. The text has at most 64 characters. |
| `render()` | `display.render()` | Shows the collected calls and empties the list. |

</div>

Because the draw calls only collect, a script can make hundreds of them in one go without waiting. Only `render()` reaches the game.

## Limits

Three server settings limit the drawing. An admin changes them under **Integrations** in the [BankSystem settings](admin/banksystem/settings.md#integrations).

| Setting | Default | Range | What it limits |
|---|---|---|---|
| **Display draw calls per frame** (`DISPLAY_MAX_DRAW_CALLS`) | `256` | 1 to 8192 | How many draw calls you can collect between two `render()` calls. |
| **Display render() calls per second** (`DISPLAY_MAX_RENDERS_PER_SECOND`) | `5` | 1 to 60 | How often you can call `render()` on one display. |
| **Display points per line series** (`DISPLAY_MAX_SERIES_POINTS`) | `1024` | 2 to 8192 | How many points one `drawLineSeries` call may hold. |

A refused `render()` keeps your collected calls, so you can try again a moment later.

### Messages

When a call is refused, you get `nil` and one of these texts:

| Text | What it means |
|---|---|
| `too many draw calls (max N)` | You collected more calls than the draw call limit allows. Call `render()`, or draw less. |
| `too many points (max N)` | The list given to `drawLineSeries` is longer than the point limit allows. Send fewer points. |
| `render() called too often (max N per second)` | The render limit is used up. Wait a moment. |
| `space must be "canvas" or "chart"` | The `space` argument is something else. |
| `color must be a whole number from 0 to 0xFFFFFFFF (0xRRGGBB or 0xAARRGGBB)` | The colour is not a valid number. |
| `x must be a finite number` (also `y`, `x1`, `w` and so on) | A coordinate is not a usable number. |
| `text must be a string` | `drawText` got no text. |
| `text too long (max 64 characters)` | The text is longer than 64 characters. |
| `disabled on this server` | An admin switched the ComputerCraft integration off. |

## Example

??? example "A line, a box and a label"

    Draws a red line across the display and a box with a label, then shows them. Run it with a display next to the computer. Use `bank_display` or `market_display` in the first line.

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

    To remove the drawing again, call `display.render()` without drawing anything first.

??? example "A moving average as one line"

    Draws a list of values as a line and its 5-value moving average over it, each as one draw call. The first four averages do not exist yet, so they stay `nil` and the average line starts with a gap. The same works in `"chart"` space with `{time, price}` points.

    ```lua title="movingaverage.lua"
    local display = peripheral.find("market_display")
    if not display then error("No display next to this computer", 0) end

    local values = {50, 52, 49, 55, 60, 58, 62, 65, 61, 66, 70, 68}
    local N = 5
    local w, h = display.getCanvasSize()
    local step = w / (#values - 1)

    local raw, avg = {}, {}
    for i, v in ipairs(values) do
      local y = h - v                      -- higher value = higher on screen
      raw[i] = {(i - 1) * step, y}
      if i >= N then
        local sum = 0
        for j = i - N + 1, i do sum = sum + values[j] end
        avg[i] = {(i - 1) * step, h - sum / N}
      end                                  -- avg[1..N-1] stay nil: a gap
    end

    display.drawLineSeries(raw, 0x888888)
    display.drawLineSeries(avg, 0xFFFF55)
    display.render()
    ```

## Related pages

- [Bank Display](banksystem/computercraft.md#bank-display): the functions of the Bank Display.
- [Market Display](stockmarket/computercraft.md#market-display): the functions of the Market Display.
- [Computers and Lua](computercraft.md): placing a computer and running your first program.
