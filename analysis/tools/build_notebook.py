"""Writes pat-4-t-analysis.ipynb without outputs; run the notebook to fill them in.

    python tools/build_notebook.py [INFO.md]

With the text of the model's Info, it also lists every quoted phrase of the last section that the page does not have.
"""
import pathlib
import re
import sys

import nbformat as nf

H = pathlib.Path(__file__).resolve().parent.parent
C = []


def md(s):
    C.append(nf.v4.new_markdown_cell(s.strip("\n")))


def code(s):
    C.append(nf.v4.new_code_cell(s.strip("\n")))


md(r"""
# PAT-4-T: analysis of the runs

## What this notebook does

The model sets households that trade favors by different strategies against each other, and asks whether arbitration tit for tat (ATFT) grows stronger when households have preferences over their partners and over the arbiters they call. Its Info reports how often each version of ATFT took over a village, how it spread among its own kind, what the preferences may cost, and where they fail.

This notebook starts from the individual runs and recomputes the figures in the Info's results. It does not run the model. The last section puts each number beside the words in the Info.
""")

md(r"""
## Data

All files are in `data/`, with a data dictionary beside each. They are results of the model, under the same license (GPL-3.0-or-later).

| File | What it is |
|---|---|
| `cells` | the settings of every combination that was run, and its number of runs |
| `takeover-runs` | villages shared by ATFT and the eight other strategies, one row per run |
| `spread-runs` | 10 households of one version among 90 of another, one row per run |
| `longrun-shares` | villages over 3,000 generations with mutation: each strategy's mean share, by run |
| `defectors-kept-trades` | what defectors' trades with the partners they keep paid them |
| `snapshot-runs` | villages of 30 without copying; counted in the total, not quoted in the Info |
| `two-villages` | the two runs of "Things to try", generation by generation |
""")

code(r"""
import math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

COLOR = {"ATFT": "#8d9096", "ATFT+P": "#2a78d6", "ATFT+A": "#e05f1c", "PAT-4-T": "#008a70"}
VERSIONS = list(COLOR)
pd.set_option("display.width", 220, "display.max_columns", None)
PURPLE, RED = "#6a58c9", "#c8373a"
plt.rcParams.update({"figure.dpi": 100, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "axes.grid.axis": "y", "grid.color": "#e4e6ea", "axes.axisbelow": True})

cells = pd.read_csv("data/cells.csv", keep_default_na=False).set_index("cell")
# what the Info calls private and public
public = cells["standing_scope"] == "global"
cells["standing"] = np.where(public, "public", "private")
cells["scores"] = np.where(public | (cells["arbiter_scores"] == "public"), "public", "private")
cells["gossip"] = np.where(public, 1.0, cells["gossip_reach"])      # public standing: everybody knows

takeover, spread, longrun, snapshot = (pd.read_csv(f"data/{f}.csv") for f in
                                       ("takeover-runs", "spread-runs", "longrun-shares", "snapshot-runs"))
kept = pd.read_csv("data/defectors-kept-trades.csv")
villages = pd.read_csv("data/two-villages.csv")

have = pd.concat([takeover.groupby("cell").size(), spread.groupby("cell").size(), snapshot.groupby("cell").size(),
                  longrun.groupby("cell")["seed"].nunique()])
assert (have.sort_index() == cells["runs"].sort_index()).all()      # no run is missing
total_runs = int(have.sum())
print(f"{total_runs:,} runs in {len(cells)} combinations of settings")
cells.groupby(["experiment", "households"])["runs"].agg(["size", "sum"]).rename(columns={"size": "combinations", "sum": "runs"})
""")

md(r"""
## The two learning rules

**In the Info.** A household scores each arbiter $s$, starting at 1. After a verdict, $v$ is 1 if it was right and 0 if it was wrong, and the score moves a fifth of the way:

$$s \leftarrow s + 0.2\,(v - s)$$

The chance of calling household $j$ is

$$P(\text{call } j) = \frac{e^{8(s_j-1)}}{\sum_k e^{8(s_k-1)}}$$

so an arbiter with a score of 1 is called about five times as often as one with a score of 0.8.
""")

code(r"""
call_ratio = math.exp(8 * (1 - 1)) / math.exp(8 * (0.8 - 1))
print(f"score 1 against 0.8: called {call_ratio:.2f} times as often")
print(f"one wrong verdict takes a score from 1 to {1 + 0.2 * (0 - 1):.1f}; a right one after it brings it back to {0.8 + 0.2 * (1 - 0.8):.2f}")
""")

md(r"""
## 1. Taking over a village

**Claim.** Both preferences make ATFT stronger. ATFT starts with 2 to 50% of the households, and the eight other strategies share the rest. A run is a **takeover** when 75 of the 100 households play some version of ATFT before a generation with none, within 300 generations.

Each point is 40 runs. The **score** is the mean over the six starting shares, with standard error $\frac{1}{6}\sqrt{\sum p(1-p)/40}$.
""")

code(r"""
STARTS = sorted(takeover["starting_share"].unique())
takeover["won"] = takeover["first_generation_75"].notna() & (
    takeover["first_generation_none"].isna() | (takeover["first_generation_75"] < takeover["first_generation_none"]))
by_start = takeover.groupby(["cell", "starting_share"])["won"].agg(["mean", "size"])
chance = by_start["mean"].unstack()
variance = (by_start["mean"] * (1 - by_start["mean"]) / by_start["size"]).unstack()
score = pd.DataFrame({"score": chance.mean(axis=1), "se": np.sqrt(variance.sum(axis=1)) / len(STARTS)})

def cell(experiment, **settings):
    '''The one combination with these settings, and the study's usual ones for the rest.'''
    usual = dict(good_arbiter_share=0.5, accuracy_spread=0.4, preference_cost=0, partner_mode="random",
                 strikes_to_leave=2, fresh_pick=True)
    if experiment == "takeover":
        usual["rivals_have_preferences"] = True
    c = cells[cells["experiment"] == experiment]
    for k, v in {**usual, **settings}.items():
        same = c[k].astype(str).str.lower() == str(v).lower() if isinstance(v, (str, bool)) else c[k].astype(float) == v
        c = c[same]
    if len(c) != 1:
        raise ValueError(f"{len(c)} combinations match {settings}")
    return c.index[0]

PRIVATE = dict(standing="private", gossip=0, scores="private")
PUBLIC = dict(standing="public")
WHO = {"private standing": PRIVATE, "public standing": PUBLIC}
main = {(w, v): cell("takeover", version=v, **s) for w, s in WHO.items() for v in VERSIONS}

fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.7), sharey=True)
for ax, w in zip(axes, WHO):
    for v in VERSIONS:
        ax.plot(STARTS, chance.loc[main[w, v]], "-o", ms=5, color=COLOR[v], label=v)
    ax.set_title(w.capitalize(), loc="left", fontsize=10)
    ax.set_xlabel("Households that start with ATFT")
    ax.xaxis.set_major_formatter(PercentFormatter(1, 0))
    ax.yaxis.set_major_formatter(PercentFormatter(1, 0))
    ax.set_ylim(-0.02, 1.02)
axes[0].set_ylabel("Runs in which ATFT took over")
axes[0].legend(frameon=False)
fig.tight_layout()

main_scores = pd.DataFrame({(w, x): [score.loc[main[w, v], x] for v in VERSIONS] for w in WHO for x in ("score", "se")}, index=VERSIONS)
main_scores.round(3)
""")

md(r"""
With private standing, the versions that keep partners pull away from the other two. With public standing, each preference helps on its own, and the two together do far better than either.

**How few households does it take?** The starting share at which a takeover becomes as likely as not, on a straight line between the points:
""")

code(r"""
def even_chance(c):
    y = chance.loc[c]
    for a, b in zip(STARTS, STARTS[1:]):
        if y[a] < 0.5 <= y[b]:
            return a + (0.5 - y[a]) * (b - a) / (y[b] - y[a])
    return math.nan

even = pd.DataFrame({w: [even_chance(main[w, v]) for v in VERSIONS] for w in WHO}, index=VERSIONS)
print("plain ATFT's best chance at any starting share:", {w: float(chance.loc[main[w, "ATFT"]].max()) for w in WHO})
even.map(lambda x: "never, up to 50%" if math.isnan(x) else f"{x:.1%}")
""")

md(r"""
**Claim.** The lead over plain ATFT holds in every mix of arbiters tried: good ones right 100%, 90%, or 80% of the time, and as few as one household in five. Poor arbiters are right half the time in all of them.
""")

code(r"""
MIXES = {"100%, half the households": (0.5, 0.5), "90%, half the households": (0.4, 0.5),
         "80%, half the households": (0.3, 0.5), "90%, one household in five": (0.4, 0.2)}
rows = []
for mix, (gap, share) in MIXES.items():
    for w, s in WHO.items():
        a, b = (score.loc[cell("takeover", version=v, accuracy_spread=gap, good_arbiter_share=share, **s)] for v in ("PAT-4-T", "ATFT"))
        rows.append({"good arbiters are right": mix, "standing": w, "PAT-4-T": a["score"], "ATFT": b["score"],
                     "difference": a["score"] - b["score"], "SE": math.hypot(a["se"], b["se"])})
mixes = pd.DataFrame(rows)
mixes.round(3)
""")

md(r"""
The lead is many standard errors wide in all eight rows.

## 2. Spreading among its own kind

**Claim.** Among plain ATFT households with private standing, PAT-4-T does no better than luck. It starts to spread once news travels, or once the village shares its scores of the arbiters.

Ten households in a village of 100 play one version, the rest play the other, and nobody mutates. If the two did equally well, the ten would end up as the whole village in 10.24% of runs: their chance on these maps, worked out from who can copy whom (it is not recomputed here). A difference counts beyond two standard errors. Runs undecided after 3,000 generations count against the claim.
""")

code(r"""
LUCK = 0.10236488898086284

def spreads(c, undecided_as=0):
    x = spread.loc[spread["cell"] == c, "final_households"]
    p = ((x == 100) | ((x > 0) & (x < 100) & bool(undecided_as))).mean()
    return p, math.sqrt(p * (1 - p) / len(x))

GOSSIP = [0, 0.1, 0.25, 0.5, 1]
rows = []
for scores in ("private", "public"):
    for g in GOSSIP:
        s = PUBLIC if (scores, g) == ("public", 1) else dict(standing="private", gossip=g, scores=scores)
        p, se = spreads(cell("spread", version="PAT-4-T", among="ATFT", **s))
        q, se_q = spreads(cell("spread", version="ATFT", among="PAT-4-T", **s), undecided_as=1)
        rows.append(dict(scores=scores, gossip=g, forward=p, se=se, back=q, se_back=se_q, beyond_luck=(p - LUCK) / se))
gossip = pd.DataFrame(rows).set_index(["scores", "gossip"])

fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.5), sharey=True)
for ax, sc in zip(axes, ("private", "public")):
    d = gossip.loc[sc]
    for y, e, v, label in (("forward", "se", "PAT-4-T", "PAT-4-T among ATFT"), ("back", "se_back", "ATFT", "ATFT among PAT-4-T")):
        ax.plot(d.index, d[y], "-o", ms=5, color=COLOR[v], label=label)
        ax.fill_between(d.index, d[y] - d[e], d[y] + d[e], color=COLOR[v], alpha=0.18, lw=0)
    ax.axhline(LUCK, color="#555555", lw=1, ls="--")
    ax.set_title(f"{sc.capitalize()} scores of the arbiters", loc="left", fontsize=10)
    ax.set_xlabel("Chance that a neighbor hears")
    ax.xaxis.set_major_formatter(PercentFormatter(1, 0))
    ax.yaxis.set_major_formatter(PercentFormatter(1, 0))
    ax.set_ylim(0, 0.7)
axes[1].text(1, LUCK + 0.01, "luck", ha="right", color="#555555")
axes[0].set_ylabel("Runs that end with the whole village")
axes[0].legend(frameon=False, loc="upper left")
fig.tight_layout()
gossip.round(3)
""")

md(r"""
With no gossip and private scores, the first row, PAT-4-T sits on the line that luck alone gives. Every other row is more than two standard errors above it.

## 3. What a preference may cost

**Claim.** Giving a favor costs 1. The two preferences still pay when each costs 0.1 a round, and stop paying near 0.18 with private standing, or 0.25 with public. The gain is the difference between two takeover scores.
""")

code(r"""
COSTS = [0, 0.025, 0.05, 0.1, 0.2, 0.4]

def gain(over, **s):
    a, b = score.loc[cell("takeover", version="PAT-4-T", **s)], score.loc[cell("takeover", version=over, **s)]
    return a["score"] - b["score"], math.hypot(a["se"], b["se"])

costs = pd.DataFrame([dict(standing=w, over=v, cost=k, **dict(zip(("gain", "se"), gain(v, preference_cost=k, **s))))
                      for w, s in WHO.items() for v in VERSIONS[:3] for k in COSTS])

def break_even(w, over):
    d = costs[(costs["standing"] == w) & (costs["over"] == over)].set_index("cost")["gain"]
    for a, b in zip(COSTS, COSTS[1:]):
        if d[a] > 0 >= d[b]:
            return a + d[a] * (b - a) / (d[a] - d[b])
    return math.nan

zero = {(w, v): break_even(w, v) for w in WHO for v in VERSIONS[:3]}

fig, ax = plt.subplots(figsize=(6.8, 3.6))
for w, c in zip(WHO, ("#b07400", "#c93a78")):
    d = costs[(costs["standing"] == w) & (costs["over"] == "ATFT")]
    ax.plot(d["cost"], d["gain"], "-o", ms=5, color=c, label=w)
    ax.fill_between(d["cost"], d["gain"] - d["se"], d["gain"] + d["se"], color=c, alpha=0.18, lw=0)
ax.axhline(0, color="#555555", lw=1, ls="--")
ax.set_xlabel("Cost of each preference, a round")
ax.set_ylabel("PAT-4-T's score minus ATFT's")
ax.legend(frameon=False)
fig.tight_layout()

print("the gain reaches zero at a cost of:")
print(pd.Series(zero).round(3).to_string())
costs.pivot(index=["standing", "over"], columns="cost", values="gain").round(3)
""")

md(r"""
The rows "over ATFT+P" show what learning about arbiters adds to keeping partners. With private standing that gain is gone at a cost of about 0.024, so it is the first preference to stop paying.

## 4. What public knowledge adds

**Claim.** Learning arbiters becomes much more valuable only when both standing and the arbiters' scores are public. The value of learning arbiters is PAT-4-T's takeover score minus ATFT+P's.
""")

code(r"""
KNOWN = {"nothing": PRIVATE, "standing only": dict(standing="private", gossip=1, scores="private"),
         "scores only": dict(standing="private", gossip=0, scores="public"), "standing and scores": PUBLIC}
value = pd.DataFrame({k: gain("ATFT+P", **s) for k, s in KNOWN.items()}, index=["value of learning arbiters", "SE"]).T
value["more than in private"] = value.iloc[:, 0] - value.iloc[0, 0]
value["SE of that"] = [math.hypot(x, value["SE"].iloc[0]) if i else math.nan for i, x in enumerate(value["SE"])]
value.index.name = "public knowledge"
value.round(3)
""")

md(r"""
Either kind alone leaves the value where it was, within the error. Both together more than double it.

## 5. The long run, and what defectors gain

**Claim.** When about a third of the households judge well, ATFT and always-refuse (ALLD) hold equal shares. With fewer good judges, refusing wins. If defectors cannot keep partners, they stay below a tenth of the village.

Strategies and preferences come and go for 3,000 generations with private standing. The shares are means over the last 2,000, from 40 runs each.
""")

code(r"""
GOOD = [0.2, 0.3, 0.4, 0.5]
longrun["strategy"] = longrun["type"].str.replace("PAT-4-T", "ATFT").str.split("+").str[0]
per_run = longrun.groupby(["cell", "seed", "strategy"])["mean_share"].sum().unstack(fill_value=0)

# three combinations were run twice, once in each half of the study; the repeats must be the same
twice = {"L-k4-pp": "L-pp-h20-9-all", "L-k2-pp": "L-pp-h50-9-all", "L-k4-gl": "L-gl-h20-9-all"}
assert all(np.array_equal(per_run.loc[a], per_run.loc[b]) for a, b in twice.items())
once = cells[(cells["experiment"] == "long run") & ~cells.index.isin(twice)]

def long_cell(good, keeps):
    c = once[(once["standing"] == "private") & (once["strategies"].astype(float) == 9)
             & (once["good_arbiter_share"] == good) & (once["who_keeps_partners"] == keeps)]
    assert len(c) == 1
    return c.index[0]

def mean_se(x):
    return x.mean(), x.std(ddof=1) / math.sqrt(len(x))

rows = []
for keeps in ("everyone", "everyone but ALLD"):
    for g in GOOD:
        d = per_run.loc[long_cell(g, keeps)]
        row = {"who may keep partners": keeps, "households that judge well": g}
        for s in ("ATFT", "ALLD"):
            row[s], row[s + " SE"] = mean_se(d[s])
        row["ATFT - ALLD"], row["SE of that"] = mean_se(d["ATFT"] - d["ALLD"])
        rows.append(row)
long = pd.DataFrame(rows).set_index(["who may keep partners", "households that judge well"])

fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.5), sharey=True)
for ax, keeps, title in zip(axes, ("everyone", "everyone but ALLD"), ("Any household may keep partners", "Defectors cannot keep partners")):
    d = long.loc[keeps]
    for s, c, label in (("ATFT", PURPLE, "ATFT, all versions"), ("ALLD", RED, "always refuse")):
        ax.plot(d.index, d[s], "-o", ms=5, color=c, label=label)
        ax.fill_between(d.index, d[s] - d[s + " SE"], d[s] + d[s + " SE"], color=c, alpha=0.18, lw=0)
    ax.set_title(title, loc="left", fontsize=10)
    ax.set_xlabel("Households that judge well")
    ax.set_xticks(GOOD)
    ax.xaxis.set_major_formatter(PercentFormatter(1, 0))
    ax.yaxis.set_major_formatter(PercentFormatter(1, 0))
    ax.set_ylim(0, 0.4)
axes[0].set_ylabel("Mean share of the village")
axes[1].legend(frameon=False)
fig.tight_layout()

d = long.loc["everyone", "ATFT - ALLD"]
crossing = next(a - d[a] * (b - a) / (d[b] - d[a]) for a, b in zip(GOOD, GOOD[1:]) if d[a] < 0 <= d[b])
print(f"ATFT and ALLD are level when {crossing:.0%} of the households judge well")
long.round(3)
""")

md(r"""
**Claim.** The bonds pay defectors nothing directly: with one good judge in five, 83% of the trades they make with a partner they keep are with another defector, where nobody gains.
""")

code(r"""
rows = {}
for g in GOOD:
    d = kept[kept["cell"] == long_cell(g, "everyone")].groupby("partner")[["trades", "payoff"]].sum()
    rows[g] = {"with another defector": d.loc["ALLD", "trades"] / d["trades"].sum(), "what those paid": d.loc["ALLD", "payoff"],
               "gain per kept trade, all partners": d["payoff"].sum() / d["trades"].sum()}
bonds = pd.DataFrame(rows).T.rename_axis("households that judge well")

# what taking the bonds away does, with one good judge in five
a, b = per_run.loc[long_cell(0.2, "everyone but ALLD")], per_run.loc[long_cell(0.2, "everyone")]
without = {s: ((a[s] - b[s]).mean(), math.hypot(mean_se(a[s])[1], mean_se(b[s])[1])) for s in ("ALLD", "ATFT")}
print("if defectors cannot keep partners, with one good judge in five, the shares change by")
print({s: f"{x:+.3f} (SE {e:.3f})" for s, (x, e) in without.items()})
bonds.round(3)
""")

md(r"""
Taking the bonds away costs defectors most of their share, though most trades inside them pay nothing. The Info's reading, that a bond keeps defectors away from households that would call an arbiter, fits this; these tables don't test it directly.

## 6. The same village twice

**In the Info, "Things to try".** One household in five starts with ATFT. With both preferences ATFT ends with 97 of the 100 households; without them it is gone. These are two single runs with seed 3: an example, not evidence.
""")

code(r"""
others = [c for c in villages.columns[2:] if c not in ("ATFT", "ALLD")]
fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.3), sharey=True)
for ax, v, title in zip(axes, ("PAT-4-T", "ATFT"), ("ATFT with both preferences", "Plain ATFT")):
    d = villages[villages["atft_version"] == v].set_index("generation")
    for y, c, label in ((d["ATFT"], PURPLE, "ATFT"), (d["ALLD"], RED, "always refuse"), (d[others].sum(axis=1), "#8d9096", "the seven others")):
        ax.plot(d.index, y, color=c, lw=1.5, label=label)
    ax.set_title(title, loc="left", fontsize=10)
    ax.set_xlabel("Generation")
axes[0].set_ylabel("Households")
axes[1].legend(frameon=False, fontsize=8, loc="center right")
fig.tight_layout()
last = villages[villages["generation"] == 300].set_index("atft_version")
last
""")

md(r"""
How typical is that? The takeover runs with the same settings, 40 seeds starting from 20%, end like this:
""")

code(r"""
typical = pd.DataFrame({v: takeover[(takeover["cell"] == main["private standing", v]) & (takeover["starting_share"] == 0.2)]
                        .set_index("seed")["final_households"] for v in ("PAT-4-T", "ATFT")})
assert list(typical.loc[3]) == [last.loc["PAT-4-T", "ATFT"], last.loc["ATFT", "ATFT"]]      # seed 3 is the pair above
pd.DataFrame({"median ATFT households at generation 300": typical.median(), "runs with 75 or more at the end": (typical >= 75).sum(),
              "runs with none at the end": (typical == 0).sum()})
""")

md(r"""
## 7. The claims made in advance

What would count as success was written down before the main runs. A difference counts beyond two standard errors, and a claim with several parts holds only if every part does.
""")

code(r"""
claims = []

def claim(name, *parts):
    '''parts: (what, difference, SE, wanted sign); wanted 0 means the difference must not lie above zero.'''
    z = [(d / e, want) for _, d, e, want in parts]
    held = all(x > 2 if want > 0 else x < -2 if want < 0 else x <= 2 for x, want in z)
    for (what, d, e, _), (x, _) in zip(parts, z):
        claims.append({"claim": name, "part": what, "difference": d, "SE": e, "difference / SE": x, "held": held})

pr, pu = "private standing", "public standing"

def over(w, version, cost=0):
    return gain(version, preference_cost=cost, **WHO[w])

def both_ways(settings, cost=0):
    p, e = spreads(cell("spread", version="PAT-4-T", among="ATFT", preference_cost=cost, **settings))
    q, f = spreads(cell("spread", version="ATFT", among="PAT-4-T", preference_cost=cost, **settings), undecided_as=1)
    return ("PAT-4-T among ATFT, against luck", p - LUCK, e, 1), ("ATFT among PAT-4-T, against luck", q - LUCK, f, 0)

mix = mixes[mixes["standing"] == pr].set_index("good arbiters are right")
claim("PAT-4-T takes over more often than ATFT", (pr, *over(pr, "ATFT"), 1))
claim("it takes both preferences", *[(f"over {v}", *over(pr, v), 1) for v in ("ATFT+P", "ATFT+A")])
claim("it holds with weaker or rarer good arbiters", *[(m, *mix.loc[m, ["difference", "SE"]], 1) for m in list(MIXES)[2:]])
claim("it holds with public standing", *[(f"over {v}", *over(pu, v), 1) for v in VERSIONS[:3]])
claim("it spreads among plain ATFT, with private standing", *both_ways(PRIVATE))
for r in (0.1, 0.25, 0.5):
    claim(f"it spreads there once {r:.0%} of neighbors hear", *both_ways(dict(standing="private", gossip=r, scores="private")))
claim("it still wins when each preference costs 0.1", *[(w, *over(w, "ATFT", 0.1), 1) for w in WHO])
for w in WHO:
    claim(f"learning arbiters is worth 0.05 a round, {w}", ("over ATFT+P", *over(w, "ATFT+P", 0.05), 1))
claim("with public standing, it spreads among ATFT at a cost of 0.05", *both_ways(PUBLIC, 0.05))
for k in ("standing only", "scores only"):
    claim(f"public {k.split()[0]} alone makes learning arbiters more valuable", ("against private", *value.loc[k, ["more than in private", "SE of that"]], 1))
claim("defectors hold on through partners of their own", ("ALLD without bonds", *without["ALLD"], -1), ("ATFT when ALLD has none", *without["ATFT"], 1))
claim("ATFT outnumbers defectors when 40% judge well", ("ATFT - ALLD", *long.loc[("everyone", 0.4), ["ATFT - ALLD", "SE of that"]], 1))

claims = pd.DataFrame(claims)
held = claims.groupby("claim", sort=False)["held"].first()
claims.round(3)
""")

md(r"""
The four claims that did not hold are the ones the Info marks: spreading among plain ATFT without any news, paying 0.05 to learn arbiters with private standing, and the two kinds of public knowledge on their own.

## Check against the Info

Each line quotes the Info and gives the number computed above.
""")

code(r"""
checks = []

def check(info, got, ok):
    checks.append({"in the Info": info, "computed": got, "result": "OK" if ok else "DIFFERS"})

pct = lambda x: f"{math.floor(100 * x + 0.5 + 1e-9)}%"      # ties round up, as in the Info
S = main_scores
check("About 56,000 runs", f"{total_runs:,}", round(total_runs, -3) == 56000)
check("called about five times as often", f"{call_ratio:.2f}", round(call_ratio) == 5)
for v, a, b in (("ATFT", "4%", "6%"), ("ATFT+P", "44%", "31%"), ("ATFT+A", "6%", "28%"), ("PAT-4-T", "58%", "66%")):
    for w, x in ((pr, a), (pu, b)):
        check(f"takeover table, {v}, {w}: {x}", f"{S.loc[v, (w, 'score')]:.1%}", pct(S.loc[v, (w, "score")]) == x)
worst = max(S.loc[v, (w, "se")] for v in VERSIONS for w in WHO)
check("to within about 3 points (one standard error)", f"at most {worst:.1%}", round(100 * worst) <= 3)
check("about 12% of the households with private standing", f"{even.loc['PAT-4-T', pr]:.1%}", pct(even.loc["PAT-4-T", pr]) == "12%")
check("7% with public", f"{even.loc['PAT-4-T', pu]:.1%}", pct(even.loc["PAT-4-T", pu]) == "7%")
top = max(chance.loc[main[w, "ATFT"]].max() for w in WHO)
check("Plain ATFT does not reach it even from half", f"best chance {top:.0%}", top < 0.5)
add = S.loc["PAT-4-T", (pr, "score")] - S.loc["ATFT+P", (pr, "score")]
check("preferring arbiters adds 14 points to it", f"{100 * add:.1f} points", round(100 * add) == 14)
twofold = S.loc["PAT-4-T", (pu, "score")] / S.loc[["ATFT+P", "ATFT+A"], (pu, "score")].max()
check("together they take over twice as often as either", f"{twofold:.2f} times the better one", 1.9 <= twofold < 2.5)
lead = (mixes["difference"] / mixes["SE"]).min()
check("The lead over plain ATFT holds in every mix of arbiters tried", f"at least {lead:.0f} SE in {len(mixes)} comparisons", lead > 2)

base, everything = gossip.loc[("private", 0)], gossip.loc[("public", 1)]
check("PAT-4-T does no better than luck", f"{base['forward']:.1%} against {LUCK:.1%}", abs(base["beyond_luck"]) < 2)
least = gossip["beyond_luck"].iloc[1:].min()
check("It starts to spread once news travels, or once the village shares its scores of the arbiters", f"every other row at least {least:.1f} SE above luck", least > 2)
ends = [gossip.loc[("private", 0), "forward"], gossip.loc[("private", 1), "forward"], gossip.loc[("public", 0), "forward"], everything["forward"]]
check("from 10% to 42% with private scores and from 26% to 59% with shared scores", ", ".join(f"{x:.1%}" for x in ends),
      all(abs(100 * x - y) <= 0.5 + 1e-9 for x, y in zip(ends, (10, 42, 26, 59))))
check("it takes over in 59% of runs", f"{everything['forward']:.1%}", pct(everything["forward"]) == "59%")
check("ATFT never comes back", f"{everything['back']:.0%} of runs", everything["back"] == 0)

at = costs[(costs["over"] == "ATFT") & (costs["cost"] == 0.1)]
check("still pay when each costs 0.1 a round", ", ".join(f"{x:+.2f}" for x in at["gain"]), ((at["gain"] / at["se"]) > 2).all())
check("stop paying near 0.18 (private)", f"{zero[pr, 'ATFT']:.3f}", round(zero[pr, "ATFT"], 2) == 0.18)
check("0.25 (public)", f"{zero[pu, 'ATFT']:.3f}", round(zero[pu, "ATFT"], 2) == 0.25)
check("with private standing it isn't worth even 0.05", f"zero at {zero[pr, 'ATFT+P']:.3f}", zero[pr, "ATFT+P"] < 0.05)

few, half = long.loc[("everyone", 0.2)], long.loc[("everyone", 0.5)]
check("When about a third of the households judge well", f"{crossing:.0%}", 0.30 <= crossing <= 0.36)
check("defectors hold 32% of the village if one household in five judges well, and 14% if half do", f"{few['ALLD']:.1%}, {half['ALLD']:.1%}",
      (pct(few["ALLD"]), pct(half["ALLD"])) == ("32%", "14%"))
check("ATFT goes from 13% to 32%", f"{few['ATFT']:.1%}, {half['ATFT']:.1%}", (pct(few["ATFT"]), pct(half["ATFT"])) == ("13%", "32%"))
most = long.loc["everyone but ALLD", "ALLD"].max()
check("they stay under 9%", f"at most {most:.1%}", most < 0.09)
check("they stay below a tenth of the village", f"at most {most:.1%}", most < 0.1)
x = bonds.loc[0.2, "with another defector"]
check("83% of the trades defectors make with a partner they keep are with another defector", f"{x:.1%}", pct(x) == "83%")
check("where nobody gains", f"{bonds['what those paid'].abs().max():.0f} in all", (bonds["what those paid"] == 0).all())

check("With both preferences ATFT ends with 97 of the 100 households", str(last.loc["PAT-4-T", "ATFT"]), last.loc["PAT-4-T", "ATFT"] == 97)
check("without them it is gone, and 99 always refuse", f"{last.loc['ATFT', 'ATFT']} and {last.loc['ATFT', 'ALLD']}",
      (last.loc["ATFT", "ATFT"], last.loc["ATFT", "ALLD"]) == (0, 99))
not_held = {"it spreads among plain ATFT, with private standing", "learning arbiters is worth 0.05 a round, private standing",
            "public standing alone makes learning arbiters more valuable", "public scores alone makes learning arbiters more valuable"}
check("What was expected, and what held", f"{int(held.sum())} of the {len(held)} claims in section 7 held", set(held.index[~held]) == not_held)

checks = pd.DataFrame(checks)
print((checks["result"] == "OK").sum(), "OK,", (checks["result"] != "OK").sum(), "DIFFERS")
pd.set_option("display.max_colwidth", None)
checks
""")

md(r"""
## Limits

- **Not a re-run.** The notebook reads saved results; it cannot show that the model produces them.

- **Summaries of each run.** For the takeover runs, the data keep the first generation with 75 ATFT households, the first with none, and the final count, not the course in between. A different definition of a takeover would need the full runs.

- **Luck.** The 10.24% that luck alone gives is taken as given.

- **One kind of village.** 100 households on one kind of map, one set of stakes, and one favor in ten going wrong. Nothing here says how the results change with them.

- **Two standard errors** is a rule of thumb, and there are many comparisons. A claim that holds at 2.5 is weaker than one that holds at 10; the table in section 7 shows which is which.

## How to run it

Run the cells from top to bottom. The notebook reads only the files in `data/`, needs no network, and takes a few seconds. It uses pandas, numpy, and matplotlib.
""")

nb = nf.v4.new_notebook(cells=C, metadata={"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                           "language_info": {"name": "python"}})
for i, c in enumerate(nb.cells):
    c["id"] = f"c{i:02}"
nf.validate(nb)
nf.write(nb, H / "pat-4-t-analysis.ipynb")
print(len(C), "cells")
if len(sys.argv) > 1:
    page = re.sub(r"[*`]|<[^>]+>", "", pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    quotes = re.findall(r'^\s*check\("([^"]+)"', "\n".join(c.source for c in C), re.M)
    print(len(quotes), "quoted phrases; not on the page:", [q for q in quotes if q not in page])
