# PAT-4-T: model description (ODD)

This model description follows the full level of OMF's ODD protocol, a standard format for describing models (draft 1.0 of the [Open Modeling Foundation](https://openmodelingfoundation.org/standards/documentation/); DOI: *to be added when the standard is adopted*). It is comprised of seven elements. The first three provide an Overview of the model's purpose, questions, validation criteria, state variables, processes, and scales. The fourth element, Design concepts, lists important concepts underlying the model's design. The remaining three elements include the Details about the model's initialization, input data representing external drivers, and the details of the submodels implementing the model's processes.

It describes version 1.0.0 of `preferential-arbitration.nlogox`, which runs in NetLogo 7.0.4. Names in `code type` are the names used in the model's code.

- [Summary](#summary)
- [1. Purpose and patterns](#1-purpose-and-patterns)
- [2. Entities, state variables, and scales](#2-entities-state-variables-and-scales)
- [3. Process overview and scheduling](#3-process-overview-and-scheduling)
- [4. Design concepts](#4-design-concepts)
- [5. Initialization](#5-initialization)
- [6. Input data](#6-input-data)
- [7. Submodels](#7-submodels)
- [References](#references)

## Summary

A complete, detailed model description, following OMF's ODD (Overview, Design concepts, Details) protocol, is provided in the seven elements below.

The overall purpose of our model is to understand whether arbitration tit for tat (ATFT; Boyd and Mathew 2021) grows stronger when households have preferences over whom they trade with and whom they ask to judge. Specifically, we are addressing the following questions: Does ATFT with both preferences (PAT-4-T) take over a village of competing strategies more often than plain ATFT? Does it need both preferences? What do public news, the supply of good judges, and the cost of a preference change? What holds it back? To consider our model realistic enough for its purpose, we use the following patterns: the rules and stakes of a single trade are those of Boyd and Mathew's model, and twelve claims about the outcome, written down before the main runs, are each marked as held or not held. No data from a real village are used.

The model includes the following entities: households, pairs of households, and the village. The state variables characterizing these entities are listed in the tables of element 2. The spatial and temporal resolution and extent are as follows. Households stand at continuous positions on a square map of 65 by 65 patches, and distances count only in units of the typical spacing between houses. One time step is one round of trades; a game lasts 20 rounds on average, a generation is one game, and the main runs last 300 or up to 3,000 generations.

The most important processes of the model, which are repeated every time step, are *picking partners*, *drawing chance events*, *trading and arbitration*, *payoffs, bonds, and scores*, *paying for preferences*, *updating standings*, and *ending the round*. Each household starts one trade with a household in reach. Both sides help or refuse by their strategies, and one intended favor in ten goes wrong. A household that is refused without cause calls a third household in reach, whose verdict puts one of the two in bad standing; a household in bad standing earns its good standing back by helping. Households that prefer partners return to the same one until it refuses twice in a row without cause. Households that prefer arbiters call those whose verdicts were right more often. Between games, households may *copy* the strategy of a household in reach, and are likelier to do so if it did better.

The most important design concepts of the model are *learning*, because callers score the arbiters by their verdicts; *sensing*, because a setting decides whether standings and scores are private or public; *interaction*, because every trade can draw in a third household; and *emergence*, because the shares of the strategies follow from copying.

The model is initialized with houses at random places, strategies assigned by the settings, and good standing for all.

## 1. Purpose and patterns

**Purpose.** The model is meant for understanding. Tit for tat keeps two neighbors helping each other, and breaks down when favors go wrong by accident: one side believes it helped, and the other received nothing. ATFT ends such a quarrel by asking a third party who is in the wrong. The model places ATFT in a village, where somebody has to be the next partner and somebody has to be the third party, and gives households two preferences: over **partners** and over **arbiters**. ATFT with both is Preferential Arbitration Tit for Tat, PAT-4-T.

**Questions.**

1. Does PAT-4-T take over a village more often than plain ATFT, when eight other strategies compete with it?
2. Does it need both preferences?
3. How do private and public standing, gossip, the supply of good arbiters, and the cost of a preference change the answer?
4. What holds it back?

**What the model is not for.** It does not predict or reconstruct how any real community settled disputes. The households stand for no community in particular.

**Patterns used as criteria.** The model is judged in two ways.

*The trade.* The trade, the mistakes, the standings, and the rule for calling an arbiter are Boyd and Mathew's (2021), as are the strategies ATFT is measured against, apart from tit for tat (TFT).

*The outcomes.* No data from a real village are used. What would count as success was written down before the main runs. A **takeover** is a run in which three households in four play some version of ATFT, before ATFT dies out and within 300 generations. The score of a version is its share of takeovers over six starting shares (2%, 5%, 10%, 20%, 30%, and 50%; 240 runs, with a standard error of about 3 points), and a difference counts when it is larger than two standard errors. A version **spreads** when 10 of 100 households take over a village that plays another version in clearly more than 10% of runs, which is about what luck alone would give.

| Claim | Result |
|---|---|
| PAT-4-T takes over more often than ATFT | held |
| it takes both preferences: PAT-4-T beats ATFT+P and ATFT+A | held |
| it holds with weaker or rarer good arbiters | held |
| it holds with public standing | held |
| it spreads among plain ATFT, with private standing | did not hold: no better than luck |
| it spreads there once neighbors hear of each other's trades | held |
| it still wins when each preference costs 0.1 | held |
| learning arbiters is worth 0.05 a round | held with public standing, not with private |
| with public standing, it spreads among plain ATFT even when each preference costs 0.05 | held |
| public standing alone, or public scores alone, makes learning arbiters more valuable | did not hold: it takes both |
| defectors hold on through partners of their own | held |
| ATFT outnumbers defectors in the long run when 40% of households judge well | held |

The takeover scores, with half the households judging right 90% of the time and the other half 50%:

| Version | Private standing | Public standing |
|---|---|---|
| ATFT | 4% | 6% |
| ATFT+P, prefers partners | 44% | 31% |
| ATFT+A, prefers arbiters | 6% | 28% |
| PAT-4-T, both | 58% | 66% |

The other results are in the model's Info tab, and the data are in `analysis/data`.

## 2. Entities, state variables, and scales

**Entities.** The model has three kinds of entities.

- **Households** trade, call arbiters, and judge. They are the breed `houses`, and the lists named below hold one item for each household. An arbiter is not a separate kind of entity: any household in reach of the caller can be one, because the model asks what happens when villagers judge each other.

- **Pairs of households** hold what one household knows or remembers about another.

- **The village** holds the time and the settings.

People within a household, goods, and land are left out. A favor has the same value for everybody, so nothing about its content enters the rules. The other breeds and the links (`halos`, `walkers`, `marks`, `partners`, `prefs`, `trades`, and `summons`) belong to the picture and have no effect on a result.

### Households

| Variable | What it represents | Unit | Changes | Type and range |
|---|---|---|---|---|
| `xcor`, `ycor` | where the house stands | patches | static | numbers, -32.5 to 32.5 |
| `strats` (also `my-strat`) | the strategy that decides its moves and calls | none | between generations | one of nine names |
| `keeps` | whether it prefers partners (P) | none | between generations | true or false |
| `learns` | whether it prefers arbiters (A) | none | between generations | true or false |
| `arb-accs` | the chance that its verdict is right | probability | static | number, 0 to 1 |
| `my-standing` | its standing, when standing is public | none | each round | "good" or "bad" |
| `pay` | what it gained from trades in this game, less the cost of its preferences | payoff | each round | any number |
| `fee` | what it earned as an arbiter in this game | payoff | each round | 0 or more |
| `gen-pay` | its gains in this generation's games | payoff | each game | any number |
| `kept` | the partner it keeps | household | each round | a household's index, or -1 for none |
| `notices` | refusals without cause from that partner, in a row | refusals | each round | whole number, 0 to `strikes-to-leave` |
| `left-list` | the partners it has left in this game | households | each round | list of indices |

### Pairs of households

| Variable | What it represents | Unit | Changes | Type and range |
|---|---|---|---|---|
| `records` | the standing of household *x* in the eyes of household *y*, when standing is private | none | each round | "good" or "bad"; good when no record exists |
| `mems` | for each side of a pair, what its strategy remembers of their last trade | none | each round | "C" (help) or "D" (refuse); "C" at first |
| `arb-rep` | the score that caller *x* gives arbiter *j*; with public scores, one score for each arbiter | none | each verdict | number, 0 to 1; 1 when no score exists |

### The village

| Variable | What it represents | Unit | Changes | Type and range |
|---|---|---|---|---|
| `round-no` | rounds played in this game | rounds | each round | whole number, 0 or more |
| `game-over?` | whether the game ended with the last round | none | each round | true or false |
| `gen-games` | games played in this generation | games | each game | whole number, 0 or more |
| `gen-rounds` | rounds played in this generation | rounds | each game | whole number, 0 or more |

The settings of element 7 are parameters and keep their values during a run. Who is in reach of whom (`in-range`) and who may trade with whom (`cand`) are worked out once from the positions, so they are not state variables. The remaining variables count events for the monitors, the plots, and the experiments, belong to the picture, or serve the variants named in element 7.

### Scales

**Time** passes in discrete steps. One step is one *round*, in which every household starts one trade; it stands for no fixed length of real time. After each round the game goes on with a chance of 95%, so a *game* lasts 20 rounds on average. A *generation* is one game, unless `games-per-generation` is set higher. The main runs last 300 generations, or up to 3,000. The two levels follow from the question: standing works within a game, and strategies spread between games.

**Space** is a square of 65 by 65 patches that does not wrap around. Houses stand at continuous positions, and patches only carry color. Distance matters in one way: two households are in reach of each other when they stand no farther apart than `reach` times the typical spacing between houses, which is the square root of the usable area (61 by 61 patches) divided by the number of households. Measuring reach in spacings keeps the number of neighbors about the same in villages of different sizes. At the default reach of 2, a household in a village of 100 has about 10 others in reach, and fewer near the edge.

## 3. Process overview and scheduling

One time step (`go`) carries out the following actions in this order. The names in italics are those of the submodels in element 7.

1. **If the last round ended a game,** the village closes it (`record-game`). With `evolve?` on, the households then carry out *copying* (`evolve-after-game`), all at the same time. A new game begins (`start-game`): standings, bonds, refusals, memories, and payoffs are cleared, and scores of the arbiters are kept.

2. ***Picking partners*** (`pick-trades`). Each household, in the fixed order of its number, picks one partner. Then one of every two households that keep each other picks a further trade (`fresh-picks`). A pair picked from both sides trades once.

3. For each pair, in the fixed order of the households' numbers:

    - ***Drawing chance events*** (`draw-events`): which favors go wrong, and which verdicts would be right.
    - ***Trading and arbitration*** (`resolve-trade`): both sides choose their moves, a side that was refused may call an arbiter, and the arbiter gives a verdict. All of this uses the standings and scores from the start of the round.

4. ***Payoffs, bonds, and scores*** (`apply-results`). Trade by trade, in the same order: `pay` and `mems` of both sides are updated, a household that keeps this partner judges its move (`notices`, `kept`, and `left-list`), the arbiter receives its `fee`, and the caller's score of the arbiter moves (`arb-rep`).

5. ***Paying for preferences*** (`pay-for-preferences`). Each household pays for the preferences it has (`pay`).

6. ***Updating standings*** (`apply-standings`). What the round's trades and verdicts say about each household is collected, together with the news that travels by gossip (`spread-news`), and the standings change (`records` or `my-standing`).

7. ***Ending the round*** (`play-round`). `round-no` rises by 1, and a draw decides whether the game goes on (`game-over?`).

The view and the plots are updated afterward. The button **play many** and the experiments run whole games without drawing them (`play-many` and `play-until-one`), with the same actions in the same order.

![A flow of six steps: choose a partner; trade; ask whether the partner's move was expected; if not, call an arbiter; the verdict; stay or leave; and on to the next round.](info/round.png)

**Why these processes.** The trade, the mistakes, and arbitration are what ATFT is about. Picking partners and picking arbiters are the two places where a village offers a choice that two players alone do not have. Standings carry the outcome of a dispute to the next trade. Copying lets the strategies compete.

**Why this order.** All trades of a round are decided from the same standings and scores, and the consequences come afterward. No household gains from acting first within a round, so the fixed order affects only which random numbers a household receives. Copying is simultaneous for the same reason: every household looks at the strategies and gains of the generation that has just ended.

## 4. Design concepts

**Basic principles.** The model builds on reciprocity in repeated games and on standing: a refusal is justified against somebody in bad standing. Boyd and Mathew (2021) showed that arbitration supports reciprocity between two players who often misperceive each other's moves. This model adds the choice of partners and the choice of arbiters. Strategies spread by copying that depends on payoffs, with a logistic rule that is common in evolutionary game theory.

**Emergence.** The shares of the strategies, the length of bonds, the share of verdicts that are right, and the share of households in good standing emerge from the trades and from copying. The rules of each strategy, the chance of a mistake, and the accuracy of each arbiter are imposed.

**Adaptation.** Households adapt in three ways: they leave a partner who keeps refusing without cause, they call arbiters with better scores more often, and they tend to copy households that did better. A household's strategy never changes within a generation.

**Objectives.** Only copying uses an objective: the household's gain per round over the generation, fees included and the cost of preferences taken off. Partners and arbiters are chosen by rules that do not calculate payoffs.

**Learning.** Households that prefer arbiters learn who judges well from the verdicts on their own calls, or from everybody's calls when scores are public. Scores carry over from game to game within a run; `setup` and **play many** start them over at 1. With private scores, a household that takes up or drops this preference loses its scores.

**Prediction.** Households make no explicit predictions. Preferring a partner or an arbiter assumes that those who behaved or judged well before will do so again.

**Sensing.** A household knows its own strategy and the moves it meant to make, and does not notice its own mistakes. It sees correctly whether it received a favor. What it knows about standing depends on `standing-scope`:

- "per pair", private standing: each side of a trade knows how the other stands with it;
- "local": the arbiter also remembers how the households it judged stand;
- "global", public standing: everybody knows how everybody stands.

With "per pair", `gossip-reach` gives the chance that a neighbor hears what a trade did to somebody's standing. Gossip can fail to arrive and never arrives wrong. After a verdict, the caller knows whether it was right, because it knows what it received. It does not know an arbiter's accuracy, only its score. When copying, a household sees the strategy, the preferences, and the gain of the household it looks at.

**Interaction.** Households interact directly by trading, by calling an arbiter, by judging, and by spreading news. They interact indirectly by copying, and through shared scores when these are public. Apart from public standing and public scores, all of this happens between households in reach.

**Stochasticity.** Random numbers decide:

- where houses stand, which households judge well, and which households start with a preference when the settings leave it to a coin;
- the first partner of a bond, and every partner of a household that keeps none;
- which favors go wrong, whether a Generous Tit for Tat household forgives, and whether a verdict is right;
- which arbiter is called;
- who hears gossip, when `gossip-reach` is between 0 and 1;
- whether the game goes on;
- whom a household looks at, whether it copies, and which strategy it takes up at random.

Mistakes and wrong verdicts are random because the model studies cooperation under errors that nobody intends. The other draws stand for circumstances that the model does not explain. All draws start from `seed`, so a run can be repeated exactly.

**Collectives.** Two households that keep each other form a bond, which exists only through the two choices. The village has no institutions of its own: no court, no leader, and no permanent arbiters.

**Observation.** The view shows the houses, colored by standing, and each round's trades and disputes. Monitors and plots show the strategies' shares, moves, disputes, standing, and mean payoff, and the share of verdicts that were right. The experiments record, for each run:

- the number of households playing each strategy or version after every generation (`evo-path` and `type-path`), from which takeovers are counted;
- the generations played (`evo-generation`);
- in the takeover runs, the share of verdicts that were right (`eff-accuracy`), and the mean accuracy of the arbiters who gave them (`chosen-accuracy`);
- in the long runs, the mean share of each type from generation 1,000 on (`type-mean-shares`), and the trades made with kept partners (`kept-trace`).

## 5. Initialization

`setup` creates the village. The draws for places, accuracies, and coins start from `seed`, and those of the run start from `seed` again.

1. **Houses** (`place-households`). `n-households` houses are placed one after the other at random, at least 0.85 spacings apart. When 300 tries fail, the required distance shrinks by a tenth. The global `positions` can hold a fixed layout instead.

2. **Accuracies** (`set-accuracies`). With `accuracy-spread` at 0, every household judges with `arbiter-accuracy`, called *m* here. Otherwise a randomly chosen share *s* of the households (`good-arbiter-share`, rounded to whole households) judges with accuracy *m* + *d* (1 - *s*), and the rest with *m* - *d s*, where *d* is `accuracy-spread`. The mean stays *m*. Settings that would put an accuracy below 0 or above 1 stop with an error.

3. **Strategies** (`read-strategies`). With `start-mix` "as set", a share `invader-share` of the households plays `invader`, and the others play `strategy`. With `evolve?` on and `start-mix` "ATFT share, the rest even", a share `starting-atft-share` plays `atft-version`, and the other eight strategies divide the rest as evenly as the number of households allows. The houses stand at random places, so the strategies are spread at random too.

4. **Preferences.** ATFT+P, ATFT+A, and PAT-4-T bring theirs with them. With `atft-version` "drawn", each of these ATFT households has each preference with a chance of one half. With `rivals-have-preferences?` on, each household with another strategy prefers partners with a chance of one half, and TFTA and CHEATER households prefer arbiters with the same chance; the others never call one.

5. **Reach** (`build-neighborhoods`). Each household's neighbors in reach are listed. Two of them may trade when each has at least one more household in reach, so that both can call an arbiter.

6. **The first game** (`start-game`). Everybody is in good standing with everybody, no bonds exist, every remembered move is "C", payoffs are 0, and every arbiter has a score of 1.

No site-specific data are used. Runs differ in `seed` and in the settings given below.

### The experiments

The model contains ten BehaviorSpace experiments. All have 100 households, `evolve?` on, and poor arbiters who are right half the time; good ones are right 90% of the time unless the table says otherwise. The three starting mixes are:

- *takeover*: a share of the village starts with one version of ATFT, the eight other strategies divide the rest, and these can have the preferences too;
- *spread*: 10 households play one version and 90 another, with no other strategy and no strategies taken up at random;
- *long run*: all nine strategies start with nearly equal shares, and preferences are drawn.

| Experiment | Start | What varies | Seeds | Runs |
|---|---|---|---|---|
| 1 | takeover | version, standing, starting share | 40 | 1,920 |
| 2 | takeover | the same, with good arbiters right 100% or 80% of the time | 40 | 3,840 |
| 3 | takeover | the same as 1, with one good arbiter in five | 40 | 1,920 |
| 4 | takeover | the same as 1, with a preference costing 0.025 to 0.4 a round | 40 | 9,600 |
| 5 | takeover | version, starting share, gossip, private or public scores | 40 | 9,600 |
| 6 | spread among ATFT | version, gossip, private or public scores | 200 | 6,000 |
| 7 | ATFT among PAT-4-T | gossip, private or public scores | 200 | 2,000 |
| 8 | PAT-4-T among ATFT | standing, cost of a preference | 200 | 2,400 |
| 9 | long run | share of good arbiters | 40 | 160 |
| 10 | long run, defectors keep no partners | share of good arbiters | 40 | 160 |

Experiments 1 to 5 last 300 generations, and 9 and 10 last 3,000. Experiments 6 to 8 end when one version is left, or after 3,000 generations. The data in `analysis/data` hold further runs, among them those under *Testing* below.

## 6. Input data

The model does not use input data to represent processes that change over time. It reads no external files.

## 7. Submodels

### Parameters

The table gives the saved value of each setting on the interface, and its value in the ten experiments. No parameter was fitted to data. "Modeler's choice" means that the value was set for this study and has no empirical source.

| Parameter | Definition | Unit | Default | Range | In the experiments | How it was selected |
|---|---|---|---|---|---|---|
| `n-households` | households in the village | households | 30 | 3 to 500 | 100 | modeler's choice |
| `reach` | how far a household can trade, call, hear, and copy | house spacings | 2 | 0.1 to 10 | 2 | modeler's choice; gives about 10 others in reach |
| `seed` | start of the random numbers | none | 1 | 0 to 100000 | 1 to 40, or 1 to 200 | one run for each seed |
| `games-to-play` | games in a run of **play many** | games | 1000 | 1 to 100000 | 300 or 3000 | modeler's choice |
| `strategy` | what most households play | none | ATFT | 12 choices | by experiment | the comparison |
| `invader` | what the rest play | none | ALLD | 12 choices | by experiment | the comparison |
| `invader-share` | share of households that play `invader` | share | 0 | 0 to 1 | 0.1 | luck alone then gives about 10% |
| `generosity` | chance that GTFT forgives a refusal | probability | 0.5 | 0 to 1 | 0.5 | modeler's choice |
| `cheat-rate` | chance that CHEATER refuses on purpose, added to `error-rate` | probability | 0.05 | 0 to 1 | 0.05 | modeler's choice |
| `strikes-to-leave` | refusals without cause, in a row, that end a bond | refusals | 2 | 1 to 10 | 2 | one mistake alone should not end a bond; 1 and 3 were tried, see *Testing* |
| `learning-rate` | how far a score moves toward the last verdict | share | 0.2 | 0 to 1 | 0.2 | modeler's choice |
| `preference-cost` | what each preference costs in a round | payoff | 0 | 0 to 2 | 0 to 0.4 | varied |
| `benefit` | what a favor gives | payoff | 3 | 0 to 10 | 3 | Boyd and Mathew (2021) |
| `cost` | what a favor costs | payoff | 1 | 0 to 5 | 1 | Boyd and Mathew (2021) |
| `error-rate` | chance that an intended favor goes wrong | probability | 0.1 | 0 to 1 | 0.1 | modeler's choice |
| `next-round-chance` | chance that the game goes on after a round | probability | 0.95 | 0 to 0.999 | 0.95 | Boyd and Mathew (2021) |
| `arbiter-accuracy` | mean chance that a verdict is right | probability | 0.8 | 0 to 1 | 0.58 to 0.75 | follows from the share of good arbiters and their accuracy |
| `accuracy-spread` | how far good and poor arbiters differ | probability | 0 | 0 to 1 | 0.3, 0.4, or 0.5 | poor arbiters are then right half the time, as with a coin toss, and good ones 80%, 90%, or 100% of the time |
| `good-arbiter-share` | share of households that judge well | share | 0.5 | 0 to 1 | 0.2 to 0.5 | varied |
| `arbiter-fee` | what a verdict costs | payoff | 0 | 0 to 2 | 0 | set to 0, to study the preferences alone |
| `fee-payer` | who pays the fee | none | caller (the paper) | caller (the paper), loser pays | no effect at a fee of 0 | Boyd and Mathew (2021) |
| `standing-scope` | who knows a household's standing | none | local | local, global, per pair | per pair or global | the least and the most that is known |
| `arbiter-scores` | who shares scores of the arbiters | none | as standing | as standing, private, public | as standing, or varied | the comparison |
| `gossip-reach` | chance that a neighbor hears what a trade did to a standing | probability | 0 | 0 to 1 | 0 to 1 | varied |
| `evolve?` | whether households copy each other | none | off | on, off | on | needed for a takeover |
| `rivals-have-preferences?` | whether the other strategies can have the preferences | none | off | on, off | on in 1 to 5, 9, and 10 | so that a gain cannot come only from being the one strategy that may choose |
| `start-mix` | how strategies are shared out at the start | none | as set | as set; ATFT share, the rest even | by experiment | the comparison |
| `atft-version` | the version that starts, and that households take up at random | none | ATFT | 5 choices | by experiment | the comparison |
| `starting-atft-share` | share of ATFT at the start | share | 0.1 | 0 to 1 | 0.02 to 0.5; 1/9 in the long runs | from rare to common; equal shares |
| `selection-strength` | how strongly gains decide copying | 1 / payoff | 0.5 | 0 to 10 | 0.5 | modeler's choice; a household that gains 2 more per round is copied 73% of the time |
| `mutation-rate` | chance of taking up a strategy at random | probability | 0.01 | 0 to 1 | 0.01; 0 in 6 to 8 | modeler's choice |

`animate?`, `show-mistakes?`, `labels?`, `show-trades`, `standing-view`, and `pace` change only the picture.

Settings without a control have their defaults in the code (`fill-in-settings`). Three of them matter here: `partner-mode` is "random", which is the way of picking partners described below; `fresh-pick?` is on; and `games-per-generation` is 1. The steepness of the preference for arbiters is fixed at 8 (`sharpness-of`), which is the modeler's choice. The remaining ones belong to variants that are off by default: partners fixed by distance or chosen by weights, arbiters chosen by distance or trust, arbiters who judge one dispute a round, and an outside arbiter. The comments at the top of the code describe them.

### Picking partners

A household picks among those it may trade with (`cand`).

- **Without the preference for partners** (`pick-partner`), it picks one at random, each with the same chance.

- **With it** (`own-pick`), it returns to the partner it keeps. When it keeps none, it picks at random among those it has not left in this game, or among all when it has left everybody, and keeps the one it picked.

- **Two households that keep each other** (`fresh-picks`) are picked from both sides and still trade only once a round. From the second round of such a bond on, one of them also trades with another household, picked at random; the two take turns. This extra trade starts no bond. It keeps the number of trades in the village from falling because partners are faithful.

### Drawing chance events

Six random numbers are drawn for each trade (`draw-events`), three for each side: whether a Generous Tit for Tat household would forgive, whether an intended favor would go wrong, and whether a verdict on this side's call would be right. They are drawn whether they are needed or not.

A favor goes wrong with the chance `error-rate`. For CHEATER, `cheat-rate` is added to this chance, up to a total of 1; the model treats its refusals on purpose like mistakes.

### Trading and arbitration

**Moves** (`hood-intended-move`). Each side means to help (C) or to refuse (D).

| Strategy | Means to help when | Calls an arbiter when refused |
|---|---|---|
| ATFT | the partner is in good standing, or it is itself in bad standing | if the partner should have helped by the same rule |
| CHEATER | as ATFT, and refuses on purpose at times | as ATFT |
| TOLERANT | as ATFT | never |
| ALLC (Always Cooperate) | always | never |
| ALLD (Always Defect) | never | never |
| TFT (Tit for Tat) | the partner helped last time | never |
| GTFT (Generous Tit for Tat) | the partner helped last time, or with the chance `generosity` | never |
| WSLS (Win-Stay, Lose-Shift) | its last intended move and the partner's last move were the same | never |
| TFTA (Tit for Tat with Arbitration) | the partner helped last time, or the arbiter found that it had | always |

"Last time" is the last trade between the two in this game (`hood-next-memory`); in their first trade, all of these strategies but ALLD mean to help. A helper whose favor goes wrong refuses in effect (`executed-move`) and believes that it helped.

**Payoffs** (`round-payoff`). A side receives `benefit` if the other helped, and pays `cost` if it helped itself. A favor that went wrong costs nothing and gives nothing.

**Calling an arbiter** (`pick-arbiter`). The candidates are all households in reach of the caller, except the partner.

- **Without the preference for arbiters** (`usual-pick`), the caller picks one at random.

- **With it** (`trust-pick`), the chance of calling household *j* rises with its score *s*; the sum runs over all candidates *k*:

    ![The chance of calling j is exp(8 (s_j - 1)), divided by the sum of exp(8 (s_k - 1)) over all candidates k.](info/eq-call.png)

    An arbiter with a score of 1 is called about five times as often as one with a score of 0.8.

**The verdict** (`arbitrator-finding` and `accused-falls?`). The arbiter reports the move that the accused made. The report is right with the chance given by that arbiter's accuracy, and otherwise states the opposite. By ATFT's rule, the accused should have helped if the caller was in good standing or the accused was in bad standing.

- If the accused should have helped and is found to have refused, the accused falls into bad standing. If it is found to have helped, the caller falls.

- If the accused was free to refuse and is found to have refused, the caller falls. If it is found to have helped, the accused falls. Only TFTA makes such calls, since ATFT and CHEATER call only when they were owed a favor.

When both sides are refused, both may call, and two verdicts are given.

### Payoffs, bonds, and scores

Every trade adds its payoffs to the `pay` of both sides. Then:

**Judging a kept partner** (`judge-partner`). A favor sets `notices` back to 0. A refusal without cause raises it by 1, and at `strikes-to-leave` the household leaves the partner and will not keep it again in this game, unless it has left everybody. ATFT, TOLERANT, and CHEATER households, whose moves depend on standing, excuse a refusal when they are in bad standing and the partner is in good standing. The other strategies count every refusal.

**The fee.** The caller pays `arbiter-fee`, or, with `fee-payer` "loser pays", the side that the verdict puts in bad standing. The arbiter receives it.

**Scoring the arbiter** (`count-verdict`). The score moves by `learning-rate`, 0.2 by default, toward *v*, which is 1 after a right verdict and 0 after a wrong one:

![The score s moves to s + 0.2 (v - s).](info/eq-score.png)

With private scores, only households that prefer arbiters keep them. With public scores, every call moves the arbiter's one score. `arbiter-scores` "as standing" makes scores public when standing is global, and private otherwise.

### Paying for preferences

With `preference-cost` above 0, a household pays it every round for each preference it has, whether it used it or not.

### Updating standings

In each trade, a side falls, makes good, or does neither. It *falls* when a verdict puts it in bad standing. It *makes good* when it meant to help, or when it was accused and the verdict did not put it in bad standing. The new standing follows from everything the round says about the household (`apply-standings` and `next-standing`):

- if it fell in any trade, its standing is bad;
- otherwise, if it was in bad standing and made good in all of them, its standing is good;
- otherwise it stays as it was.

Meaning to help is enough: a household in bad standing whose favor goes wrong is in good standing afterward, unless a verdict puts it in the wrong.

What the round says depends on `standing-scope`. With "per pair", it is the one trade between the two households. With "local", an arbiter's own verdicts also change the records it holds. With "global", it is all trades of the household.

**Gossip** (`spread-news`). With `gossip-reach` above 0, each household in reach of a trader, apart from the partner, hears with that chance what the trade did to the trader's standing, and adds it to what it knows from its own trades of the round. News of a trade in which the trader did not fall goes only to those who see the trader in bad standing, since it can change nothing for the others.

### Ending the round

The game goes on with the chance `next-round-chance`. The number of rounds in a game therefore follows a geometric distribution, with a mean of 20 at the default.

### Copying

At the end of a generation, each household *i* looks at one household *j* in reach, picked at random (`evo-revise`). It takes over *j*'s strategy and preferences with the chance

![The chance that i copies j is 1 / (1 + exp(-0.5 (pi_j - pi_i))).](info/eq-copy.png)

where π is a household's gain per round in the generation, fees included and the cost of preferences taken off, and 0.5 is `selection-strength`. Then, with the chance `mutation-rate`, it takes up one of the nine strategies at random instead. A household that takes up ATFT this way gets the version set by `atft-version`; one that takes up another strategy gets its preferences by coin when `rivals-have-preferences?` is on, and none otherwise. Accuracy as an arbiter is never copied.

### Testing

**The two rules that keep bonds going** were varied in takeover runs with PAT-4-T, 240 for each number (`takeover-runs.csv`; the standard error is about 3 points):

| Rule | Private standing | Public standing |
|---|---|---|
| as described: two refusals end a bond, and an extra trade | 58% | 66% |
| one refusal ends a bond | 55% | 52% |
| three refusals end a bond | 50% | 60% |
| no extra trade for two households that keep each other | 50% | 65% |

Plain ATFT reaches 4% and 6% in the same villages, so PAT-4-T's lead does not depend on these two choices. No such test was made for `error-rate`, `learning-rate`, the steepness of 8, `reach`, `selection-strength`, or `mutation-rate`.

**An exact calculation** (`compute-exact-button`, typed in the command center) gives the expected payoffs of small villages where the trades and the arbiters are known in advance. It does not cover households with preferences, arbiters of different accuracy, or gossip.

## References

- Boyd, R., and Mathew, S. (2021). Arbitration supports reciprocity when there are frequent perception errors. *Nature Human Behaviour*, 5(5), 596-603. https://doi.org/10.1038/s41562-020-01008-1

- Grimm, V., Railsback, S. F., Vincenot, C. E., Berger, U., Gallagher, C., DeAngelis, D. L., ... and Ayllón, D. (2020). The ODD protocol for describing agent-based and other simulation models: A second update to improve clarity, replication, and structural realism. *Journal of Artificial Societies and Social Simulation*, 23(2).

- Open Modeling Foundation (2026). *OMF's ODD protocol: a standard for model descriptions* (draft 1.0). https://openmodelingfoundation.org/standards/documentation/
