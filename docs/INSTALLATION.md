# Installation and local development

## Prerequisites

- Node.js 22.12+ and npm (Vite 8 requires a recent Node 22 release)
- Python 3.12 for matching Lambda runtime (the API tests are compatible with Python 3.9+)
- AWS SAM CLI only for local Lambda emulation or deployment

## Frontend

From the repository root, install dependencies and start Vite:

```sh
npm install
npm run typecheck
npm run dev -- --port 5173
```

In another terminal, start the Python adapter for the existing Lambda handler:

```sh
USE_MOCK=true CORS_ORIGIN=http://localhost:5173 python backend/local_api.py
```

Open `http://localhost:5173`. The Vite dev server uses a relative API URL unless `VITE_API_BASE_URL` is set. The Python adapter defaults to `127.0.0.1:3000`, invokes the unchanged Lambda handler, and returns explicit mock responses when `USE_MOCK=true`.

## Backend tests and local API

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s backend -p 'test_*.py'
```

AWS SAM remains an optional way to emulate the Lambda resource. For everyday local work, use `python backend/local_api.py` and test `http://127.0.0.1:3000/health`. Mock responses carry `mock: true`; they do not test Bedrock.
