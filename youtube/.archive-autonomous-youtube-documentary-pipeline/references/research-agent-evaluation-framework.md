# Research Agent — Topic Evaluation Framework

## Ranking Formula

```
Score = CPM × Evergreen_Score × Competition_Weight
```

Where `Competition_Weight`:
- `low` = 2.0 (fewer than 10 competing videos on this angle)
- `medium` = 1.0 (10-50 competing videos)
- `high` = 0.4 (50+ competing videos)

## Evaluation Dimensions

| Dimension | Range | What It Measures |
|-----------|-------|------------------|
| CPM estimate | $15-35 | Revenue per 1000 views for this niche/topic |
| Evergreen score | 1-10 | Will this still be relevant in 2 years? |
| Competition level | low/medium/high | How saturated is this exact angle? |
| Search volume signal | rising/stable/declining | Trending direction |
| Production complexity | low/medium/high | Stock footage vs custom animation |

## Topic Source: Rotating Pool

- 20-30 evergreen topics in the target niche
- Each run picks N topics sequentially, wraps around
- Rotation index persisted in `_rotation_index.txt`
- Seasonal context injected into evaluation prompt

## AI Prompt Configuration

- Model: grok-4.20
- Temperature: 0.7
- Timeout: 45s per topic
- Parallel: ThreadPoolExecutor, max 3 concurrent
- Fallback: heuristic evaluation if API fails

## Session Learnings (2026-05-08)

- grok-4.20 consistently produced quality evaluations: $22-28 CPM, 8-9/10 evergreen
- 5 topics per run is optimal — balances variety with API cost
- Seasonal signals (e.g., "summer market patterns") help bias toward timely content without sacrificing evergreen value
- Final script title may differ from original brief title — this is expected and healthy