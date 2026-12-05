---
title: "Gestapelte dauerhafte News"
description: "Warum dauerhafte News-Ereignisse sich früher stapelten, wie sie jetzt zurückgenommen werden und wie du die Stapel einer alten Welt zurücksetzt."
---

# Gestapelte dauerhafte News { #stacked-permanent-news }

Diese Seite betrifft nur **dauerhafte** Ereignisse: Ereignisse mit `"reversal": "none"` oder einem letzten Schritt mit `permanent`, zum Beispiel die Entdeckung der Amethystdruse. Andere Ereignisse klingen von selbst ab.

## Das Problem in älteren Versionen { #the-problem-in-older-versions }

Ein dauerhaftes Ereignis konnte immer wieder feuern. Jede Auslösung schob den Standardpreis des Markts weiter, sodass manche Märkte beim niedrigstmöglichen Preis landeten und andere weit über ihrem normalen Preis. Welten aus älteren Versionen tragen diese Stapel noch.

## Seit 2.2.2 { #since-222 }

Ein dauerhaftes Ereignis feuert nur einmal, bis es zurückgenommen wurde. Beim Laden einer Welt aus einer älteren Version werden die bisherigen Auslösungen einmal aus dem News-Verlauf gezählt, höchstens 10 pro Ereignis. Ein Ereignis, das öfter gefeuert hat, wird in größeren Schritten zurückgenommen und braucht daher nicht länger als eines, das 10-mal gefeuert hat.

Jedes dauerhafte Ereignis hat ein Gegenereignis, das es zurücknimmt und mit [`undoes`](advanced-events.md#undoing-a-permanent-change) benannt ist. Du kannst Stapel auf zwei Arten auflösen.

## Schneller Weg: Stapel abbauen { #fast-way-reset-stacks }

Klicke im [Fenster des News-Plugins](index.md#the-news-plugin-window) neben **Alle stoppen** auf **Stapel abbauen**. Ein Dialog mit dem Titel **Gestapelte News abbauen?** erklärt, was passiert, und du bestätigst mit **Abbauen**. Er hat eine Checkbox, **Märkte automatisch wieder öffnen, wenn sich der Preis eingependelt hat**, die standardmäßig aus ist.

Wenn du bestätigst:

- Jede Auslösung jedes gestapelten dauerhaften Ereignisses wird sofort rückgängig gemacht. Der Standardpreis jedes betroffenen Markts kehrt auf sein normales Niveau zurück (den Preis der Voreinstellung oder den Preis vor der ersten gestapelten Auslösung), und das Ereignis kann wieder feuern.
- Jeder betroffene Markt wird für Spieler geschlossen, damit die Markt-Bots den Preis auf das neue Niveau bringen können. Ein Markt, der schon geschlossen war, bleibt geschlossen.
- Mit gesetzter Checkbox öffnet der Server jeden Markt, den er geschlossen hat, wieder. Er öffnet ihn, wenn der Preis etwa 2% von seinem Ziel entfernt ist, aber nicht, bevor der Markt eine Minute geschlossen war. Hat sich der Preis nach 10 Minuten Serverzeit nicht eingependelt, öffnet er den Markt trotzdem und schreibt eine Warnung ins Server-Log.
- Ohne die Checkbox bleiben die Märkte geschlossen, bis du sie wieder öffnest.
- Öffnest du einen Markt vorher selbst, lässt der Server ihn danach in Ruhe.
- Der Timer des Gegenereignisses wird nicht neu gestartet: Es gibt nichts mehr zurückzunehmen, und die nächste Auslösung des dauerhaften Ereignisses startet ihn wieder.

Der Ergebnisdialog listet jedes zurückgesetzte Ereignis und jeden Markt mit der Stapelzahl und dem Standardpreis davor und danach.

## Langsamer Weg: nichts tun { #slow-way-do-nothing }

Das Gegenereignis feuert so oft, wie das dauerhafte Ereignis gefeuert hat. Die erste Rücknahme kann 3 bis 21 Tage nach der Auslösung des dauerhaften Ereignisses passieren (`undoDelaySeconds`), jede weitere 1 bis 3 Tage nach der vorherigen (`undoRepeatDelaySeconds`). Jede Rücknahme bringt den Standardpreis einen Schritt näher an den normalen Preis, und die letzte landet genau darauf. Erst dann kann das dauerhafte Ereignis wieder feuern. Die Märkte bleiben die ganze Zeit offen.

`/stockmarket news info`, `/stockmarket news list` und die Details eines Ereignisses zeigen, wie viele Rücknahmen ausstehen und wann die nächste passieren kann.

## Welchen Weg wählen { #which-way-to-choose }

Nimm **Stapel abbauen** bei einer Welt, die aus einer älteren Version aktualisiert wurde und deren Märkte stark festhängen, oder wenn du nicht Tage warten willst. Überlasse es den Gegenereignissen, wenn die Stapel klein sind und du lieber Preise hast, die sich schrittweise erholen, ohne dass ein Markt schließt.

## Welche News betroffen sind { #which-news-are-affected }

StockMarket liefert 11 dauerhafte Ereignisse mit. Jedes hat ein Gegenereignis, das es zurücknimmt. Alle stehen unter [Mitgelieferte Ereignisse](default-events.md).

| Dauerhaftes Ereignis | Gegenereignis | Märkte |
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

Die Gegenereignisse sind selbst dauerhaft, nehmen aber nur zurück, was schon da ist. Ein Gegenereignis betrifft nur die Märkte, die noch eine Änderung seines dauerhaften Ereignisses tragen, egal was in seiner eigenen `markets`-Liste steht.

Deine eigenen dauerhaften Ereignisse brauchen ein eigenes Gegenereignis: ein Ereignis mit `undoes` auf die `id` des dauerhaften Ereignisses. Ohne eines feuert das dauerhafte Ereignis nur einmal, und das Server-Log warnt bei jedem Neuladen davor.

## Verwandte Seiten { #related-pages }

- [News-System](index.md): das Fenster des News-Plugins.
- [Fortgeschrittene Ereignisse](advanced-events.md#undoing-a-permanent-change): `undoes` in einer Ereignisdatei.
- [Referenz der Ereignisdatei](event-reference.md): `undoDelaySeconds` und `undoRepeatDelaySeconds`.
- [Mitgelieferte Ereignisse](default-events.md): jedes mitgelieferte Ereignis.
