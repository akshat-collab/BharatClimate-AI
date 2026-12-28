# System design

Describes the system as it is on this branch, and what to change next.

## Requirements

**Functional:** list stations and current conditions, forecast temperature and rainfall up to 14 days, score climate risk, raise alerts, and show these on a map, dashboard and reports.

**Non-functional (assumed, not yet agreed):** demo and education scale, one backend instance, a first map load within a few seconds, and no official warning guarantees.

## Architecture

```text
React + Vite (map, dashboard, alerts, reports)
        |  HTTP /api
        v
FastAPI (app/api/routes.py)
        |--> data_service --> stations_history.csv  (cached in memory)
        |--> ml_service   --> models/*.keras        (heuristic fallback)
        |--> SQLite (alerts)

Offline: india_weather_rainfall_data.xlsx --> preprocessing and training
```

## Data

| Store | Contents | Lifetime |
|---|---|---|
| `stations_history.csv` | 406 stations, 400 rows each, latest date 2025-02-10 | Loaded once per process |
| SQLite `alerts` | Alerts derived from each station's latest row | Seeded only when empty |
| Forecast caches | Per station and per (horizon, limit) | 30 minutes, in process |

## API

See the README for the endpoint table. `/api/forecast-cities` is the heaviest call: it forecasts many stations in one request.

## Reliability gaps

| Gap | Effect | Suggested change |
|---|---|---|
| Data ends 2025-02-10 | "Forecasts" start from an old date | Add a scheduled ingest, and show the data date in the UI |
| Alerts seeded once | Rule or data changes do not reach an existing database | Rebuild alerts on data refresh |
| `/api/cache-clear` is an unauthenticated GET | Anyone can force reloads | Require a key and use POST |
| CORS allows every origin | Any site can call the API | Configure an allowed list |
| Model failures only print | Silent switch to the heuristic | Log it, and report the model used per response |
| `model_used` reflects availability | Can say `lstm` after a fallback | Record the method with each forecast |
| Metrics show 1 training epoch | Model quality is uncertain | Retrain and evaluate on a held-out period |

## Scale

With LSTM enabled, each station needs two model predictions per forecast day, so 200 stations over 14 days is 5,600 calls in one request. This has not been timed here. If it is slow, predict in batches, or precompute forecasts after each data refresh and serve them from storage.

## Trade-offs

| Choice | Benefit | Cost | Revisit when |
|---|---|---|---|
| CSV in memory | Simple, fast reads | No incremental updates; one copy per process | Live ingest is added |
| SQLite | No server to run | Limited concurrent writes | More than one backend instance |
| In-process cache | No extra service | Not shared, lost on restart | Horizontal scaling |
| Heuristic fallback | API stays up without TensorFlow | Lower quality, easy to miss | Forecasts drive decisions |

## Order of work

1. Show the data date and the forecast method in the UI.
2. Refresh data and rebuild alerts on a schedule.
3. Protect `cache-clear` and restrict CORS.
4. Precompute forecasts, then consider Postgres and a shared cache if traffic requires it.
