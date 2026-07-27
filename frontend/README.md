# TalentInsight AI frontend

This is the React interface for TalentInsight AI.

## Development

```bash
npm run dev
```

The command starts both the Vite frontend and the FastAPI API. The frontend proxies `/api` requests to the local backend automatically.

## Product flow

1. Upload an optional job-description PDF to enable role-match scoring.
2. Upload a résumé PDF to generate candidate signals and an explainable readiness score.
3. Use Talent Copilot to ask résumé-grounded follow-up questions.

For the full project overview and the verified XGBoost benchmark, see the [root README](../README.md).
