# Runs a docs bot script (trader.lua / grid.lua, read from docs/stockmarket/computercraft.md) against a simulated
# Market Interface, checks what it does and writes <bot>.json for render.py.
# Needs: pip install lupa pillow.  Usage: python sim.py trader.lua 30 && python sim.py grid.lua 10
#        python render.py ../../docs/assets/images/stockmarket
import json, math, os, random, re, sys, textwrap
from lupa import LuaRuntime, LuaError

def price_path(n, seed):
    rnd = random.Random(seed)
    p, out = 100.0, []
    for i in range(n):
        p += 4.2 * math.sin(i / 9.0) * 0.55 + rnd.gauss(0, 1.6) + (100 - p) * 0.04
        out.append(round(p, 2))
    return out

class Sim:
    def __init__(self, prices, step):
        self.prices, self.step, self.t = prices, step, 0.0
        self.orders, self.next_id = {}, 1000
        self.events, self.trace, self.log = [], [], []
        self.items, self.settings = 0, {}

    def price(self):
        i = min(int(self.t // self.step), len(self.prices) - 1)
        return self.prices[i]

    def advance(self, secs):
        end = self.t + secs
        while self.t < end:
            self.t = min(end, (int(self.t // self.step) + 1) * self.step)
            p = self.price()
            for oid, o in list(self.orders.items()):  # a limit order fills once the price reaches it
                if (o["side"] == "buy" and p <= o["price"]) or (o["side"] == "sell" and p >= o["price"]):
                    del self.orders[oid]
                    self.items += 1 if o["side"] == "buy" else -1
                    assert self.items >= 0, "sold items it never bought"
                    self.events.append({"t": self.t, "kind": o["side"], "price": o["price"]})
            self.trace.append({"t": self.t, "price": p, "items": self.items,
                               "orders": sorted([o["side"], o["price"]] for o in self.orders.values())})
            if self.t >= len(self.prices) * self.step:
                raise LuaError("Terminated")

def run(script, step, n=240, seed=7):
    sim = Sim(price_path(n, seed), step)
    lua = LuaRuntime(unpack_returned_tuples=True)
    g = lua.globals()

    def market_order(side):
        def f(acc, item, amount):
            sim.items += amount if side == "buy" else -amount
            assert sim.items >= 0, "sold items it never bought"
            sim.events.append({"t": sim.t, "kind": side, "price": sim.price()})
            return True
        return f

    def limit(acc, item, amount, price):
        sim.next_id += 1
        sim.orders[sim.next_id] = {"side": "buy" if amount > 0 else "sell", "price": price}
        return sim.next_id

    def orders(acc):
        return lua.table_from([lua.table_from({"id": i, "item": "minecraft:diamond", "type": o["side"],
                                               "amount": 1, "filled": 0, "price": o["price"]})
                               for i, o in sim.orders.items()])

    def cancel(oid):
        return sim.orders.pop(oid, None) is not None

    market = lua.table_from({
        "accounts": lambda: lua.table_from([lua.table_from({"nr": 12, "name": "Me", "type": "personal"})]),
        "price": lambda item: sim.price(),
        "buy": market_order("buy"), "sell": market_order("sell"),
        "limit": limit, "orders": orders, "cancel": cancel,
    })
    g.peripheral = lua.table_from({"find": lambda name: market if name == "market_interface" else None})
    g.sleep = lambda s: sim.advance(s)
    g.print = lambda *a: sim.log.append(" ".join(str(x) for x in a))
    g.settings = lua.table_from({"load": lambda: True, "save": lambda: True,
                                 "get": lambda k, d=None: sim.settings.get(k, d),
                                 "set": lambda k, v: sim.settings.__setitem__(k, v)})
    try:
        page = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "stockmarket", "computercraft.md")
        code = dict(re.findall(r'```lua title="([^"]+)"\n(.*?)```', open(page, encoding="utf-8").read(), re.S))[script]
        code = textwrap.dedent(code).rstrip(" ")  # the examples sit in collapsed blocks
        lua.execute(code)
    except LuaError as e:
        if "Terminated" not in str(e):
            raise
    return sim

if __name__ == "__main__":
    script, step = sys.argv[1], float(sys.argv[2])
    sim = run(script, step)
    kinds = [e["kind"] for e in sim.events]
    print(script, "events:", len(kinds), "buys", kinds.count("buy"), "sells", kinds.count("sell"))
    print("\n".join(sim.log[-4:]))
    if "trader" in script:  # buy and sell must alternate: never two buys in a row
        assert all(a != b for a, b in zip(kinds, kinds[1:])), kinds
        assert kinds and kinds[0] == "buy"
    else:  # grid: after Ctrl+T no orders are left
        assert not sim.orders, sim.orders
        assert "Stopped, open orders cancelled" in sim.log
    json.dump({"step": step, "prices": sim.prices, "events": sim.events, "trace": sim.trace},
              open(script.replace(".lua", ".json"), "w"))
    print("ok")
