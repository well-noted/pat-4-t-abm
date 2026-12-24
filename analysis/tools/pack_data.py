"""Packs the study's run tables into analysis/data, one row per run, with a data dictionary beside each file.

    python pack_data.py RUNS [RUNS ...]

Each RUNS is a folder of finished runs: one folder per task, with the BehaviorSpace table in table.csv. The task's name gives
the combination of settings, as in the column "cell" of cells.csv, and ends in "-s" and three digits. The run tables hold about
130 MB, mostly the course of every run, and are not published; the packed files keep what the notebook needs from each run, and
this script shows how they were made.

The runs were made with the model before some of its settings got their present names; RENAMED gives the old name of each. Tables
with the present names work too.
two-villages.csv comes from the strategy counts the model prints after each generation.
"""
import csv, math, os, re, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "..", "data"); csv.field_size_limit(10 ** 9)
VERSIONS = {"n": "ATFT", "p": "ATFT+P", "a": "ATFT+A", "pa": "PAT-4-T"}
KEEP = {"all": "everyone", "noALLD": "everyone but ALLD", "onlyATFT": "only ATFT"}

RENAMED = {"arb-accuracy": "arbiter-accuracy", "arb-cost": "arbiter-fee", "continue-prob": "next-round-chance", "habit-cost": "preference-cost",
           "high-accuracy-share": "good-arbiter-share", "initial-atft-share": "starting-atft-share", "range-spacings": "reach",
           "rival-traits?": "rivals-have-preferences?"}

def table(path):
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    h = next(i for i, r in enumerate(rows) if r and r[0] == "[run number]")
    return [dict(zip([RENAMED.get(x, x) for x in rows[h]], [x.strip('"') for x in r])) for r in rows[h + 1:] if r]

def groups(s): return [g.split() for g in re.findall(r"\[([^\[\]]+)\]", s)]
def ints(s): return [int(float(x)) for x in s.strip("[]").split()]
def num(x): return f"{float(x):.10g}"
def column(r, start): return next(v for k, v in r.items() if k.startswith(start))

cells, takeover, spread, longrun, snapshot = {}, [], [], [], []
kept = defaultdict(lambda: [0, 0.0])
for src in sys.argv[1:]:
    for task in sorted(os.listdir(src)):
        if not os.path.isdir(os.path.join(src, task)): continue
        cell = re.sub(r"-s\d{3}$", "", task); part = cell.split("-"); kind = part[0]
        for r in table(os.path.join(src, task, "table.csv")):
            assert float(r["ticks"]) == 1, (task, "unfinished run")
            c = dict(cell=cell, experiment={"T": "takeover", "C": "spread", "L": "long run", "S": "snapshot"}[kind], households=r["n-households"],
                standing_scope=r["standing-scope"], arbiter_scores=r.get("arbiter-scores", "as standing"), gossip_reach=num(r.get("gossip-reach", 0)),
                arbiter_accuracy=num(r["arbiter-accuracy"]), accuracy_spread=num(r["accuracy-spread"]), good_arbiter_share=num(r["good-arbiter-share"]),
                preference_cost=num(r.get("preference-cost", 0)), version="", among="", rivals_have_preferences=r["rivals-have-preferences?"],
                strikes_to_leave=r["strikes-to-leave"], fresh_pick=r["fresh-pick?"], partner_mode=r["partner-mode"], arbiter_sharpness=num(r["arbiter-sharpness"]),
                who_keeps_partners="", strategies="", games=r["games-to-play"], benefit=r["benefit"], cost=r["cost"], error_rate=r["error-rate"],
                next_round_chance=r["next-round-chance"], arbiter_fee=r["arbiter-fee"], reach=r["reach"], mutation_rate=r["mutation-rate"], selection_strength=r["selection-strength"])
            if kind == "T":
                c["version"] = r["atft-version"]; path = ints(r['evo-path "ATFT"'])
                first = lambda f: next((g for g, x in enumerate(path) if f(x)), "")
                takeover.append((cell, num(r["starting-atft-share"]), r["seed"], first(lambda x: x >= 75), first(lambda x: x == 0), path[-1], len(path) - 1))
            elif kind == "C":
                i, j = part[1].split("_in_"); c["version"], c["among"] = VERSIONS[i], VERSIONS[j]
                spread.append((cell, r["seed"], int(float(r[f'last type-path "{VERSIONS[i]}"'])), r["evo-generation"]))
            elif kind == "L":
                old = len(part) == 3; c["who_keeps_partners"] = KEEP["all" if old else part[4]]; c["strategies"] = "9" if old else part[3]
                for name, share in groups(r["type-mean-shares 1001"]): longrun.append((cell, r["seed"], name, num(share)))
                for keeper, partner, trades, pay in groups(r.get("kept-trace", "")):
                    if keeper.split("+")[0] == "ALLD":
                        k = kept[cell, r["seed"], partner]; k[0] += float(trades); k[1] += float(pay)
            else:
                c["version"] = VERSIONS[part[1]]
                snapshot.append((cell, r["invader"], r["seed"], num(r['payoff-of "ATFT"']), num(r["payoff-of invader"])))
            assert cells.setdefault(cell, c) == c, (cell, {k: (v, cells[cell][k]) for k, v in c.items() if cells[cell][k] != v})

def write(name, head, rows):
    with open(os.path.join(DATA, name + ".csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)
    print(name, len(rows), os.path.getsize(os.path.join(DATA, name + ".csv")) // 1024, "KB")

os.makedirs(DATA, exist_ok=True)
runs = {}
for name, rows in (("T", takeover), ("C", spread), ("S", snapshot)):
    for r in rows: runs[r[0]] = runs.get(r[0], 0) + 1
for cell, seed in {(r[0], r[1]) for r in longrun}: runs[cell] = runs.get(cell, 0) + 1
head = list(next(iter(cells.values()))) + ["runs"]
write("cells", head, [list(c.values()) + [runs[k]] for k, c in sorted(cells.items())])
order = lambda rows: sorted(rows, key=lambda r: tuple((0, float(x), "") if re.fullmatch(r"-?[\d.e+-]+", str(x)) else (1, 0, str(x)) for x in r))
write("takeover-runs", ["cell", "starting_share", "seed", "first_generation_75", "first_generation_none", "final_households", "generations"], order(takeover))
write("spread-runs", ["cell", "seed", "final_households", "generations"], order(spread))
write("longrun-shares", ["cell", "seed", "type", "mean_share"], order(longrun))
write("defectors-kept-trades", ["cell", "seed", "partner", "trades", "payoff"], order([(*k, num(a), num(b)) for k, (a, b) in kept.items()]))
write("snapshot-runs", ["cell", "invader", "seed", "payoff_resident", "payoff_invader"], order(snapshot))
