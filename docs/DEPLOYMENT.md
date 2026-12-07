# AWS deployment

Current verified site: https://d3thkwn43ywr4g.cloudfront.net. Stack `campuscare-ai` in `ap-southeast-1` is CREATE_COMPLETE and uses `apac.amazon.nova-micro-v1:0`, `UseMock=false`. See `submission/DEPLOYMENT_STATUS.md` for evidence and remaining manual checks.

For a no-AWS-resource public demo, use the Render Blueprint in `render.yaml`. It builds the frontend and serves the existing Python handler in explicitly marked mock mode from one HTTPS web service. The Render deployment still requires connecting this repository to a Render account. See [Render free service limits](https://render.com/docs/free) before selecting the free plan: the service sleeps after 15 idle minutes and cold-starts on the next request.

## Prerequisites

1. An AWS account or Sandbox role permitted to create Lambda, API Gateway, CloudFormation, S3, CloudFront, IAM roles/policies and SAM deployment artifacts.
2. Confirm the account region and supported service quotas. The previous proposed region, `ap-southeast-5`, has not been verified for this account.
3. For real AI, enable a Bedrock model in that region and confirm account/model access. Supply both the accepted Bedrock model ID and its exact foundation-model or inference-profile ARN. Mock responses require USE_MOCK=true. Missing model configuration in real mode returns HTTP 503.
4. Review expected charges before creating the stack; CloudFront and other AWS resources may incur charges. This repository does not deploy automatically on push.

## Manual deployment

```sh
npm install
python -m pip install -r requirements.txt
python -m unittest discover -s backend -p 'test_*.py'
npm run build
sam build --template-file template.yaml
sam deploy --guided
```

Set `BedrockModelId`, `BedrockModelArn`, and `UseMock` in SAM guided configuration. `BedrockModelArn` scopes the runtime role to one exact resource. After stack creation, use the `ApiUrl`, `FrontendBucket`, and `DistributionId` outputs, rebuild with the API URL, upload the static site, and invalidate the distribution:

```sh
VITE_API_BASE_URL="$(aws cloudformation describe-stacks --stack-name campuscare-ai --query "Stacks[0].Outputs[?OutputKey=='ApiUrl'].OutputValue | [0]" --output text)" npm run build
BUCKET="$(aws cloudformation describe-stacks --stack-name campuscare-ai --query "Stacks[0].Outputs[?OutputKey=='FrontendBucket'].OutputValue | [0]" --output text)"
DISTRIBUTION="$(aws cloudformation describe-stacks --stack-name campuscare-ai --query "Stacks[0].Outputs[?OutputKey=='DistributionId'].OutputValue | [0]" --output text)"
aws s3 sync dist/ "s3://${BUCKET}/" --delete
aws cloudfront create-invalidation --distribution-id "$DISTRIBUTION" --paths '/*'
```

The GitHub workflow offers a manual deployment input that defaults to false. Configure `AWS_DEPLOY_ROLE_ARN` as a repository secret and `AWS_REGION`, `BEDROCK_MODEL_ID`, `BEDROCK_MODEL_ARN`, and `USE_MOCK` as repository variables before choosing the deployment input. Use OIDC trust scoped to this repository and approved branch. Local deployment has succeeded using temporary Sandbox credentials. The GitHub OIDC deployment workflow has not been run in this account.
