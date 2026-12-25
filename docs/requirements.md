# FPL lineup recommendations
**Phase 1 requirements · Draft 0.1 · 22 December 2026**  
Project owner · Leonardo Cambisaca | Review pending

## The decision

Before the next deadline, a time-constrained manager wants to know which eleven players to start, how to order substitutes and which changes are worth considering. The manager makes the final decision. The service never edits the FPL account.

The MVP uses the existing squad for one gameweek. Transfers, captaincy, chips, season planning and user-specific risk preferences are outside the first release.

## What the manager receives

| Input or output | Acceptance check |
|---|---|
| Squad | Accept 15 distinct players with 2 goalkeepers, 5 defenders, 5 midfielders and 3 forwards. Explain invalid or unresolved entries. Provide manual entry if permitted account access cannot supply the current squad. |
| Current lineup | Optional for selection. Require it before describing specific swaps or estimating improvement over the user's XI. |
| Recommendation | Return exactly 11 starters, the formation, the reserve goalkeeper and three ordered outfield substitutes. Every squad member appears once. |
| Explanation | Show projected starter points and the forecast timestamp. Explain changes in plain language with optional supporting statistics. Distinguish projected gains from actual outcomes. |
| Unavailability | Identify missing or stale inputs. Use a labeled baseline only if its inputs pass their own checks. Otherwise withhold the recommendation and explain why. Log failures and notify the operator. |

## Selection policy

Predict each player's next-gameweek points using information available at forecast time. Include zero-point nonappearances in the target. Refresh shared forecasts daily. Compare retraining after each completed gameweek with less frequent schedules before choosing a cadence.

For each player i, let x_i be 1 for starters and 0 otherwise. Maximize the sum of x_i times predicted points under these limits.

| Position | Minimum | Maximum |
|---|---:|---:|
| Goalkeeper | 1 | 1 |
| Defender | 3 | 5 |
| Midfielder | 2 | 5 |
| Forward | 1 | 3 |

Select exactly 11. Sort within positions, evaluate the top eligible players for each of eight formations and return the highest total. Verify against exhaustive selection on test squads, including ties. A deterministic tie rule remains to be chosen.

The optimizer maximizes projected starter points. Automatic substitutions can change the realized score. Initially order outfield substitutes by predicted points as a heuristic. Evaluate eligible replacements using the rules for the season under test. Keep the reserve goalkeeper separate.

[Official formation and substitution guidance](https://www.premierleague.com/en/news/2174899/fpl-basics-managing-your-team)

## Evaluation contract

1. Reconstruct the inputs available before each deadline, including the historical availability of injury reports and ownership data. Exclude features whose historical timing cannot be established.
2. Use early gameweeks for training, later weeks for model selection and an untouched final period for evaluation. Record forecast cutoff, model version, data version and simulation seed.
3. Compare season-to-date and previous-five-gameweek average points with the candidate model. Use identical squads, formation logic and scoring for all methods. Define missing-history handling before testing.
4. Generate legal random and ownership-weighted squads separately where historical data permits. Validate budget feasibility, positional counts and club limits. Report spending, player frequencies and overlap. Treat each population as a simulation assumption.
5. Score realized points after automatic substitutions, excluding captain bonuses and chip effects. For each baseline, average paired point differences across squads within each gameweek, then average those weekly differences. Report uncertainty accounting for shared outcomes and dependence across weeks.
6. Report player MAE and RMSE separately from lineup uplift. Include weekly win rate, formation violations and failure rates. Report inconclusive and negative results. Simulations alone cannot establish gains for real managers.

## Operational targets and open decisions

- Proposed response targets are p95 under one second and p99 under three seconds. Measure end-to-end latency under a documented workload.
- Refresh predictions daily. Specify a freshness cutoff and deadline-day refresh policy before release. Test stale forecasts, failed inference and unavailable fallback data.
- Prefer CPU execution. Obtain approval before incurring service costs.
- Verify historical data coverage, permissible squad access and season-specific rules. Choose the fallback baseline and evidence threshold for deployment before final testing.

## Ownership and review

Leonardo proposed the user, scope, position-based selection, paired synthetic evaluation, shared daily forecasts and fallback behavior. Mentor support included mathematical formalization, uncertainty analysis and drafting these acceptance checks. No implementation or measured performance is claimed.

- [ ] Explain the limits of five gameweeks of simulated evidence.
- [ ] Review the draft and identify revisions.
- [ ] Defend the separation between forecasting and lineup selection.
