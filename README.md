# CampusCare AI

CampusCare AI is a student support companion adapted from the PartyRock concept. It offers a non-clinical urgency check, weekday study plan, practical advice, general support-resource guidance, and a contextual chat. It does not diagnose or replace qualified support.

## Current project status

The linked GitHub repository was confirmed empty before this implementation. The project now has a local Git commit and an AWS SAM deployment scaffold. A public deployment and real Bedrock call have not been verified. The repository push still requires GitHub credentials from the shell, and the competition brief has not been located. Demo responses are visibly labeled in the interface.

## Run locally

Requirements: Node.js 22 and Python 3.12+.

```sh
npm install
npm run dev
```

Configure `VITE_API_BASE_URL` to the API Gateway base URL (including `/prod`) in `.env.local`. Never put AWS credentials in frontend variables.

The backend uses demo responses when `USE_MOCK=true` or `BEDROCK_MODEL_ID` is blank. To use Bedrock, set the model ID to one enabled in your AWS account and region, set `USE_MOCK=false`, and give the Lambda role permission scoped to that model. Credentials use the boto3 credential chain and are never bundled into the browser.

## Test and build

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s backend -p 'test_*.py'
npm run build
```

## AWS deployment

The SAM template deploys API Gateway, one Python Lambda handling five routes, a private S3 bucket, and a CloudFront HTTPS distribution. CORS is scoped to the CloudFront distribution, and Lambda Bedrock permission is scoped to the configured model ARN (or the foundation-model ARN derived from its ID). Confirm account quotas, region support, model access, and Sandbox restrictions before deployment.

```sh
sam build --template-file template.yaml
sam deploy --guided
```

If no model is configured, sample responses return `mock: true` and the UI displays a demo-mode badge. After deployment, build with the API URL, upload `dist/` to the SAM bucket output, and invalidate CloudFront. Full commands are in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

The GitHub Actions workflow validates pushes and pull requests. AWS deployment is a manual dispatch requiring explicit opt-in because it creates billable resources. Configure `AWS_REGION`, optional `BEDROCK_MODEL_ID`, `BEDROCK_MODEL_ARN`, `USE_MOCK`, and the `AWS_DEPLOY_ROLE_ARN` secret with narrowly scoped OIDC trust. Never store access keys.

## Safety and privacy

- Inputs are bounded and processed in memory; messages are not persisted or logged by the application.
- Immediate-risk phrases return generic urgent guidance without a model call. Phrase detection is incomplete and is not crisis monitoring.
- No unverified local hotlines or university contacts are listed. Use your university's official support directory and local emergency services.
- Avoid sharing identifying details. No regulatory compliance claim is made.

## Architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). Competition requirements, deadline, pitch deck, demo video, screenshots, and social post still need confirmation against the official Round 2 brief.
