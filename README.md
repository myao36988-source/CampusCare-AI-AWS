# CampusCare AI

CampusCare AI is a React, TypeScript, and Vite student support companion adapted from the PartyRock concept. It offers a non-clinical urgency check, weekday study plan, practical advice, general support-resource guidance, and a contextual chat. It does not diagnose or replace qualified support.

## Current project status

The linked GitHub repository was confirmed empty before this implementation. A README was published there; the complete application is in the local Git commit and AWS SAM scaffold. The local Git push lacks shell credentials, and browser upload is awaiting approval for an extension permission required to read local files. A public deployment and real Bedrock call have not been verified. The competition brief has not been located. Demo responses are visibly labeled in the interface.

## Run locally

Requirements: Node.js 22.12+ and Python 3.12+.

```sh
npm install
npm run typecheck
npm run dev
```

Configure `VITE_API_BASE_URL` to the API Gateway base URL (including `/prod`) in `.env.local`. For a local Lambda API, start it with SAM local API after building the template. Never put AWS credentials in frontend variables.

The backend uses demo responses when `USE_MOCK=true` or `BEDROCK_MODEL_ID` is blank. To use Bedrock, set `BEDROCK_MODEL_ID` to a model actually enabled in your AWS account and region, set `USE_MOCK=false`, and give the Lambda role the required Bedrock invoke permission. AWS credentials are obtained through the normal boto3 credential chain and are never bundled into the browser.

## Test and build

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s backend -p 'test_*.py'
npm run build
```

## AWS deployment

The SAM template deploys an API Gateway REST API, one Python Lambda handling five routes, a private S3 bucket, and a CloudFront HTTPS distribution. CloudFront and S3 availability, account quotas, region support, Bedrock model access, and sandbox restrictions must be confirmed in the target account before deployment. CORS is scoped to the CloudFront distribution created by the stack, and the Lambda Bedrock permission is scoped to the configured model ARN (or the foundation model ARN derived from its ID).

```sh
sam build --template-file template.yaml
sam deploy --guided
```

Supply a verified model ID only after checking account access. If no model is supplied, sample responses are returned with `mock: true` and the UI displays a demo-mode badge. No cloud resources have been created from this workspace.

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
