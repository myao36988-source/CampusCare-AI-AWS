# CampusCare AI

CampusCare AI is a React, TypeScript, and Vite student support companion adapted from the PartyRock concept. It offers a non-clinical urgency check, weekday study plan, practical advice, general support-resource guidance, and a contextual chat. It does not diagnose or replace qualified support.

## Project status

Live AWS website: **https://d3thkwn43ywr4g.cloudfront.net** (verified 7 December 2026).

The Singapore deployment uses CloudFront/private S3, API Gateway, Python 3.12 Lambda and real Amazon Bedrock Converse with `apac.amazon.nova-micro-v1:0`, `USE_MOCK=false`. All five AI routes, real browser interaction and mobile viewport checks passed. See [deployment evidence](submission/DEPLOYMENT_STATUS.md) and [public URL](submission/PUBLIC_URL.txt). The Innovation Sandbox lease/budget governs availability. A separate physical-device/network check remains manual. The optional Render Blueprint remains a Mock demonstration.

## Run locally

Requirements: Node.js 22.12+ and Python 3.12+ (Python 3.9+ works for the handler tests).

```sh
npm install
npm run typecheck
npm run dev
```

In a second terminal, start the local web adapter:

```sh
USE_MOCK=true CORS_ORIGIN=http://localhost:5173 python backend/local_api.py
```

Open `http://localhost:5173`. The adapter invokes the existing Lambda handler without changing it and sets the local CORS origin. Demo output is marked with `mock: true` and by the frontend banner. To test a real Bedrock response locally, configure the normal boto3 credentials and an enabled `BEDROCK_MODEL_ID` in the backend process, and set `USE_MOCK=false`; never put AWS credentials in frontend variables.

The backend uses demo responses only when `USE_MOCK=true`. Missing `BEDROCK_MODEL_ID` in real mode returns HTTP 503. To use Bedrock, set `BEDROCK_MODEL_ID` to a model actually enabled in your AWS account and region, set `USE_MOCK=false`, and give the Lambda role the required Bedrock invoke permission. AWS credentials are obtained through the normal boto3 credential chain and are never bundled into the browser.

## Test and build

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s backend -p 'test_*.py'
npm run build
```

## AWS deployment

For Windows temporary credentials, actual permission probes, existing LabRole support, and HTTPS verification, see [Learner Lab continuation](docs/LEARNER_LAB.md).

The SAM template deploys an API Gateway REST API, one Python Lambda handling five routes, a private S3 bucket, and a CloudFront HTTPS distribution. It remains available for AWS deployment; no AWS settings or credentials are included in the Render demo setup.

### Public demo deployment

`Dockerfile` and `render.yaml` define one free Render web service that builds the Vite frontend and serves it with the Python adapter. The service uses the same origin for the page and API, sets `USE_MOCK=true`, does not need secrets, and exposes `/health` for health checks. Connect the repository and deploy the Blueprint from the `feature/campuscare-ai` branch. The first deployment creates the public URL; verify `/health` and the five API operations before sharing it.

Render's free web services sleep after 15 minutes without traffic and can take about a minute to wake on the next request. They are suitable for a low-cost demonstration but do not provide always-on production availability. See [Render free service limits](https://render.com/docs/free).

```sh
sam build --template-file template.yaml
sam deploy --guided
```

Supply a verified model ID only after checking account access. If no model is supplied in real mode, the API returns HTTP 503. Sample responses require `USE_MOCK=true` and display a demo-mode badge. The campuscare-ai stack has been deployed successfully in ap-southeast-1.

Build the frontend with its deployed API URL, then upload `dist/` to the bucket output by SAM and invalidate CloudFront:

```sh
VITE_API_BASE_URL=https://YOUR_API_ID.execute-api.YOUR_REGION.amazonaws.com/prod npm run build
aws s3 sync dist/ s3://YOUR_FRONTEND_BUCKET/ --delete
aws cloudfront create-invalidation --distribution-id YOUR_DISTRIBUTION_ID --paths '/*'
```

The GitHub Actions workflow validates pushes and pull requests. AWS deployment is a manual dispatch with an explicit `deploy_aws=true` choice because it creates billable AWS resources. Configure repository variable `AWS_REGION`, optional `BEDROCK_MODEL_ID`, optional exact `BEDROCK_MODEL_ARN`, and optional `USE_MOCK`; configure secret `AWS_DEPLOY_ROLE_ARN` with a role trusted only for this repository and branch. The role needs scoped SAM/CloudFormation, Lambda, API Gateway, S3 and CloudFront deployment permissions. Do not store access keys.

## Safety and privacy

- Inputs are bounded and processed in memory. The function does not persist messages or log request bodies.
- Immediate-risk keyword matches return urgent generic advice without a model call. Keyword checks can miss risk; this is not a safety monitor.
- The app does not display unverified local hotlines or university numbers. Students should use their university's official support directory and local emergency services.
- Avoid sharing names, addresses, student numbers, or other identifying details.
- No regulatory compliance claim is made.

## Architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). Competition requirements, deadline, pitch deck, demo video, screenshots, and social post still need confirmation against the official Round 2 brief and user-provided local context.
