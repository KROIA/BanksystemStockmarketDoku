---
title: "Stacked permanent news"
description: "Why permanent news events used to stack, how they are reversed now, and how to reset the stacks of an old world."
---

# Stacked permanent news

This page only matters for **permanent** events: events with `"reversal": "none"` or a `permanent` last step, such as the amethyst geode discovery. Other events fade out by themselves.

## The problem in older versions

A permanent event could fire again and again. Every firing moved the market's default price further, so some markets ended at the lowest possible price and others far above their normal price. Worlds from older versions still carry these stacks.

## Since 2.2.2

A permanent event fires only once until it has been reverted. When a world from an older version loads, its past firings are counted once from the news history, at most 10 per event. An event that fired more often reverts in larger steps, so it takes no longer than one that fired 10 times.

Each permanent event has a counterpart event that reverts it, named with [`undoes`](advanced-events.md#undoing-a-permanent-change). You can resolve stacks in two ways.

## Fast way: Reset stacks

Click **Reset stacks** in the [News plugin window](index.md#the-news-plugin-window), next to **Stop all**. A dialog titled **Reset stacked news?** explains what happens and asks you to confirm with **Reset**. It has one checkbox, **Automatically reopen markets when the price has settled**, which is off by default.

When you confirm:

- Every firing of every stacked permanent event is undone at once. The default price of each affected market goes back to its normal level (the preset price, or the price before the first stacked firing), and the event can fire again.
- Each affected market is closed for players, so the market bots can move the price to the new level. A market that was already closed stays closed.
- With the checkbox ticked, the server reopens each market it closed. It reopens it when the price is within about 2% of its target, but not before the market has been closed for one minute. If the price hasn't settled after 10 minutes of server time, it reopens the market anyway and writes a warning to the server log.
- Without the checkbox, the markets stay closed until you reopen them.
- If you reopen a market yourself before that, the server leaves it alone from then on.
- The counterpart's timer is not restarted: nothing is left to revert, and the next firing of the permanent event arms it again.

The result dialog lists every event and market that was reset, with the stack count and the default price before and after.

## Slow way: do nothing

The counterpart event fires as many times as the permanent event fired. The first reversal can happen 3 to 21 days after the permanent event fired (`undoDelaySeconds`), every further one 1 to 3 days after the previous one (`undoRepeatDelaySeconds`). Each reversal moves the default price a step closer to the normal price and the last one lands exactly on it. Only then can the permanent event fire again. Markets stay open the whole time.

`/stockmarket news info`, `/stockmarket news list` and the event details show how many reversals are pending and when the next one can happen.

## Which way to choose

Use **Reset stacks** for a world updated from an older version whose markets are badly stuck, or whenever you don't want to wait days. Leave it to the counterparts when the stacks are small and you prefer prices that recover gradually without closing any market.

## Which news are affected

StockMarket ships 11 permanent events. Each has a counterpart that reverts it. All of them are in [Default events](default-events.md).

| Permanent event | Counterpart | Markets |
|---|---|---|
| `amethyst_geode_discovery` | `amethyst_geode_exhausted` | `minecraft:amethyst_shard` |
| `cod_overfishing_crisis` | `cod_grounds_recovered` | `minecraft:cod`, `minecraft:cooked_cod` |
| `copper_seam_discovery` | `copper_seam_depleted` | `minecraft:copper_ingot`, `minecraft:copper_block`, `minecraft:raw_copper` |
| `deepslate_quarry_expansion` | `deepslate_quarry_closed` | `minecraft:cobbled_deepslate`, `minecraft:deepslate` |
| `gold_reserve_standard` | `end_of_gold_standard` | `minecraft:gold_ingot` |
| `import_tariff_treaty` | `import_tariff_lifted` | `minecraft:iron_ingot`, `minecraft:gold_ingot` |
| `luxury_goods_tax` | `luxury_tax_repealed` | `minecraft:diamond`, `minecraft:emerald`, `minecraft:gold_ingot` |
| `metals_export_embargo` | `metals_embargo_lifted` | `minecraft:iron_ingot`, `minecraft:copper_ingot`, `minecraft:gold_ingot` |
| `mint_recoinage_reform` | `mint_recoinage_completed` | `minecraft:gold_ingot`, `minecraft:iron_ingot` |
| `shulker_shell_shortage` | `shulker_raids_resume` | `minecraft:shulker_shell` |
| `sugarcane_plantation_boom` | `sugarcane_plantation_blight` | `minecraft:sugar_cane`, `minecraft:sugar`, `minecraft:paper` |

The counterparts are permanent events too, but they only revert what is already there. A counterpart affects only the markets that still carry a change of its permanent event, whatever its own `markets` list says.

Your own permanent events need a counterpart of their own: an event with `undoes` set to the permanent event's `id`. Without one, the permanent event fires only once, and the server log warns about it on every reload.

## Related pages

- [News system](index.md): the News plugin window.
- [Advanced events](advanced-events.md#undoing-a-permanent-change): `undoes` in an event file.
- [Event file reference](event-reference.md): `undoDelaySeconds` and `undoRepeatDelaySeconds`.
- [Default events](default-events.md): every shipped event.
