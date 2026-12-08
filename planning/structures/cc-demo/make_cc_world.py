# Makes the "CC Demo" world for the CC: Tweaked screenshots: a copy of DemoCorner with a datapack that builds
# a Bank Interface station and a Market Interface station east of the home corner, plus the docs' example
# programs on the two computers (computer 0 = bank, computer 1 = market; each starts its monitor program).
# Usage: python make_cc_world.py "<saves dir>"   (needs nbtlib; the game must be closed)
# In the game: open "CC Demo", stand anywhere, run /function ccdemo:build (you become the blocks' owner).

import json, os, re, shutil, sys, textwrap
import nbtlib

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "docs"))

saves = sys.argv[1]
src, dst = os.path.join(saves, "DemoCorner"), os.path.join(saves, "CC Demo")
if os.path.exists(dst):
    sys.exit(f"{dst} exists; delete it first")
shutil.copytree(src, dst, ignore=shutil.ignore_patterns("session.lock"))

lvl = nbtlib.load(os.path.join(dst, "level.dat"))
lvl["Data"]["LevelName"] = nbtlib.String("CC Demo")
lvl["Data"]["DataPacks"]["Enabled"].append(nbtlib.String("file/ccdemo"))
lvl.save()

# Example programs straight from the docs pages, so the world runs what the pages show.
def scripts(page):
    text = open(os.path.join(DOCS, page), encoding="utf-8").read()
    # the examples sit in collapsed blocks, indented by 4
    return {k: textwrap.dedent(v).rstrip(" ") for k, v in re.findall(r'```lua title="([^"]+)"\n(.*?)```', text, re.S)}

STARTUP = {
    0: 'local a = peripheral.find("bank_interface").accounts()\n'
       'if a and a[1] then shell.run("balancemonitor", a[1].nr) else print("no account") end\n',
    1: 'shell.run("ticker")\n',
}
for cid, page in ((0, "banksystem/computercraft.md"), (1, "stockmarket/computercraft.md")):
    d = os.path.join(dst, "computercraft", "computer", str(cid))
    os.makedirs(d)
    for name, code in scripts(page).items():
        open(os.path.join(d, name), "w", encoding="utf-8", newline="\n").write(code)
    open(os.path.join(d, "startup.lua"), "w", newline="\n").write(STARTUP[cid])
json.dump({"computer": 1}, open(os.path.join(dst, "computercraft", "ids.json"), "w"))

# Floor top is y=-61 (superflat), the home corner spans x 6..26, z -13..6.
# Bank station (x 40..45): chest -> hopper -> Bank Interface -> hopper -> chest, computer + 3x2 monitor.
# Market station (x 50..53): Market Interface, computer, 3x2 monitor. All fronts face south (the camera).
def monitor(x0, y0, z):
    # No multiblock data: CC links the monitors itself. Placed by script they still flicker until one block
    # is placed again (user note 2026-12-08), so the first one is set to air and back at the end.
    cmds = [f"setblock {x0 + x} {y0 + y} {z} computercraft:monitor_advanced[facing=south]"
            for y in range(2) for x in range(3)]
    return cmds + [f"setblock {x0} {y0} {z} air", cmds[0]]

cmds = [
    "fill 36 -60 -3 56 -52 4 air",
    "setblock 41 -58 0 chest[facing=south]{Items:[{Slot:0b,id:\"minecraft:diamond\",count:32},"
    "{Slot:1b,id:\"minecraft:iron_ingot\",count:64}]}",
    "setblock 41 -59 0 hopper[facing=east]",
    "setblock 42 -59 0 banksystem:bank_interface_block",
    "setblock 42 -60 0 hopper[facing=east]",
    "setblock 43 -60 0 chest[facing=south]",
    "setblock 43 -59 0 computercraft:computer_advanced[facing=south]{ComputerId:0,On:1b}",
    *monitor(43, -58, 0),
    "setblock 50 -60 0 stockmarket:market_interface_block",
    "setblock 51 -60 0 computercraft:computer_advanced[facing=south]{ComputerId:1,On:1b}",
    *monitor(51, -59, 0),
    "data modify block 42 -59 0 Owner set from entity @s UUID",
    "data modify block 50 -60 0 Owner set from entity @s UUID",
    "tp @s 47.5 -60 7.5 180 15",
    'tellraw @s "CC Demo built. Computer 0: bank (balancemonitor), computer 1: market (ticker)."',
]
fn = os.path.join(dst, "datapacks", "ccdemo", "data", "ccdemo", "function")
os.makedirs(fn)
open(os.path.join(fn, "build.mcfunction"), "w", newline="\n").write("\n".join(cmds) + "\n")
json.dump({"pack": {"pack_format": 48, "description": "CC Demo scene"}},
          open(os.path.join(dst, "datapacks", "ccdemo", "pack.mcmeta"), "w"))
print("done:", dst)
