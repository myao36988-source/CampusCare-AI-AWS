# Installation and local development

## Prerequisites

- Node.js 22.12+ and npm (Vite 8 requires a recent Node 22 release)
- Python 3.12 for matching Lambda runtime (the API tests are compatible with Python 3.9+)
- AWS SAM CLI only for local Lambda emulation or deployment

## Frontend

From the repository root:

```sh
npm install
cp .env.example .env.local
npm run typecheck
npm run dev
```

Set `VITE_API_BASE_URL` in `.env.local` to the API base URL, including the stage path such as `/prod`. For frontend-only development, the app will show a clear service connection error until the API is running.

## Backend tests and local API

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s backend -p 'test_*.py'
sam local start-api --template template.yaml --warm-containers EAGER
```

To exercise the local API, set `USE_MOCK=true` on the local Lambda environment (for SAM, use an env JSON file supplied with `--env-vars`). Mock responses are examples only and carry `mock: true`; they do not test Bedrock.
