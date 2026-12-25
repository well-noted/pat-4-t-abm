# Preferential Arbitration Tit for Tat (PAT-4-T)

Neighbors trade favors, some favors go wrong, and a third household judges the quarrels; the model asks what happens when households can choose whom they trade with and whom they ask.

Version v1.0.0 | GPL v3 or later | Author: Thomas Tuoti

[Read the wiki](https://well-noted.github.io/pat-4-t-abm/), or [run the model in your browser](https://well-noted.github.io/pat-4-t-abm/#Run%20it%20in%20your%20browser).

![Nine houses on a dark map. Two of them quarrel over an empty box, a third judges, and the pair goes on trading.](info/bond.gif)

<sup>*A quarrel that a partnership survives. The household in the white ring gets an empty box from its partner and asks a household ringed in lime, one that judges well. The verdict is right, the partner falls into bad standing (its house turns gray), and the partner makes amends in the next round. Nine households, all PAT-4-T, `seed` 44. Rendered by Logos modeling software.*</sup>

## Video

[![A village of nine houses. One was cheated, one is in bad standing, and a third judged between them; a play button invites a click.](info/video.png)](https://youtu.be/sHHAu5a_i8I)

<sup>*Two arbitrations from start to finish, one judged rightly and one wrongly, and then the same village with and without the preferences. 72 seconds, on YouTube.*</sup>

## What it is

Two neighbors who help each other both gain, as long as each can count on the other. Tit for tat keeps such a pair going: help those who help you, and refuse those who don't. It breaks down when favors go wrong by accident; one neighbor believes it helped, the other got nothing, and each now has a reason to refuse the next favor.

**Arbitration tit for tat** (ATFT), proposed by Boyd and Mathew (2021), ends that quarrel by asking a third party who is in the wrong. The one in the wrong makes up for it by helping, and the trade goes on.

This model puts ATFT in a village and gives its households two preferences: **partners** they return to, and **arbiters** they have learned to rely on. ATFT with both is PAT-4-T. The model asks whether the preferences make ATFT stronger against eight other strategies, among them always refusing and plain tit for tat.

![Two houses quarrel over an empty box, a third judges, and the two go on trading.](info/hero.png)

<sup>*The idea in three scenes: an empty box arrives, a third house judges, and the pair goes on.*</sup>

**The households stand for no community in particular.** The model says what follows from its rules, not how people settled disputes anywhere.

## What it found

About 56,000 runs, almost all with villages of 100 households. What would count as success was written down before the main runs (Info section "What the runs gave"):

- **Both preferences make ATFT stronger.** Averaged over six starting shares, PAT-4-T took over the village in 58% of runs when households know only their own trades, and in 66% when everybody knows how everybody stands. Plain ATFT managed 4% and 6%.

- **Partners matter most when little is known.** With private standing, preferring partners alone reaches 44%, and preferring arbiters adds 14 points to it. With public standing neither gets far alone; together they take over twice as often as either.

![Two panels of lines. PAT-4-T takes over far more often than plain ATFT at every starting share.](info/chart-takeover.png)

<sup>*How often ATFT took over a village it shared with the eight other strategies, which could have the preferences too. Half the households judge well.*</sup>

- **Among plain ATFT households it needs word of mouth.** With private standing, PAT-4-T spreads there no better than luck. It starts to spread once news travels, or once the village shares its scores of the arbiters.

- **The preferences can cost something and still pay.** Giving a favor costs 1; the two preferences still pay when each costs 0.1 a round, and stop paying near 0.18 (private) or 0.25 (public).

- **Defectors can keep partners too.** When about a third of the households judge well, ATFT and always-refuse hold equal shares; with fewer good judges, refusing wins.

![Two panels. Defectors hold more of the village when few households judge well, unless they cannot keep partners.](info/chart-judges.png)

<sup>*Villages in which strategies and preferences come and go for 3,000 generations, starting from equal shares. Bands are one standard error.*</sup>

These results are for one kind of map and one set of stakes: a favor worth 3 that costs 1, with one favor in ten going wrong (Info section "Limits").

## Run it

You need [NetLogo](https://ccl.northwestern.edu/netlogo/) 7.0.4 (free) or the [Logos app](https://github.com/well-noted/Logos). Open `preferential-arbitration.nlogox`, choose the settings, and press `setup`, then `go`. It needs no other file, and the Info tab is inside the model.

![The interface in the dark theme, with its settings in colored groups and a village of nine houses with a dispute.](info/interface-dispute.png)

<sup>*The interface with the Preferences group open, at the verdict of the quarrel in the moving picture. Rendered by Logos modeling software.*</sup>

To watch a quarrel:

- Set `strategy` to PAT-4-T, `standing-scope` to per pair, `arbiter-accuracy` to 0.7, and `accuracy-spread` to 0.4. Half the households now judge right nine times in ten; the other half might as well toss a coin.

- Press `setup`, then `follow next dispute`. `step phase` shows a round one step at a time.

- Press `select` and click a house to follow it.

To let strategies spread:

- Set `n-households` to 100, `start-mix` to "ATFT share, the rest even", and `starting-atft-share` to 0.2.

- Set `atft-version` to PAT-4-T, and turn `rivals-have-preferences?` on.

- Turn `evolve?` on and `animate?` off, then press `setup` and `go`.

Then set `atft-version` to ATFT and run the same `seed` again. The same seed and settings give the same run.

![A village of 100 houses, some ringed in lime, in shades from ivory to blue.](info/village.png)

<sup>*The village of 100 after about 300 generations, `seed` 3. Ivory houses are in good standing with everyone, and bluer ones with fewer; a lime ring marks a household that judges well. Rendered by Logos modeling software.*</sup>

## Model description

[ODD.md](ODD.md) describes the whole model in the ODD format (Overview, Design concepts, Details): its variables, its parameters, the order of events, and every rule.

## Repeat the experiments

The ten experiments behind the results are in the model, under Tools > BehaviorSpace. Together they are about 38,000 runs, and most of them take hours; to try one, copy it and shorten its list of seeds. The same settings and seed give the same run.

## Analysis notebook

`analysis/pat-4-t-analysis.ipynb` recomputes the results in the Info from the individual runs, and ends with each number beside the words in the Info. It opens in Jupyter or in the Notebooks tab of the [Logos app](https://github.com/well-noted/Logos). The data are in `analysis/data/`, each file with a `.dictionary.toml`.

## Data and credits

| What | Source | License |
|---|---|---|
| The runs in `analysis/data/` | results of this model | GPL v3 or later, same as the model |
| The trade, the mistakes, standing, the rule for calling an arbiter, and the strategies apart from TFT | Boyd and Mathew (2021); written anew for this model | GPL v3 or later (this model's code) |
| The village, the two preferences, gossip, and the good and poor arbiters | additions of this model | GPL v3 or later |

The model uses no data about any community or person.

## Cite this model

```
Tuoti, T. (2026). Preferential Arbitration Tit for Tat (PAT-4-T) (version 1.0) [NetLogo model]. GitHub: https://github.com/well-noted/pat-4-t-abm.
```

PAT-4-T modifies the strategy proposed in this article. Please cite it too:

Boyd, R., and Mathew, S. (2021). Arbitration supports reciprocity when there are frequent perception errors. *Nature Human Behaviour*, 5(5), 596-603. [doi:10.1038/s41562-020-01008-1](https://doi.org/10.1038/s41562-020-01008-1)

## License

Copyright 2026 Thomas Tuoti. The model (its code, its Info tab, its pictures, its run data, and its documentation) is free software under the GNU General Public License, version 3 or (at your option) any later version; see `LICENSE`.
