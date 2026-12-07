# Learner Lab deployment continuation

## Local temporary credentials (Windows)

Start the lab in AWS Academy. Read its actual region and obtain all three fields from AWS Details / AWS CLI. Do not paste credentials into chat, GitHub, frontend environment files, or screenshots.

From the checkout run `.venv\Scripts\python scripts\configure_lab.py` interactively. Inputs are hidden. The script calls STS before saving a profile outside the checkout in `../private-aws/credentials`, with a Windows ACL restricted to the current user's SID. A failed STS call saves nothing. Repeat when credentials expire. No IAM user or long-lived key is created.

In the terminal used for subsequent commands:

```powershell
$env:AWS_SHARED_CREDENTIALS_FILE = (Resolve-Path ../private-aws/credentials).Path
$env:AWS_PROFILE = 'campuscare-lab'
$env:AWS_DEFAULT_REGION = 'YOUR_VERIFIED_LAB_REGION'
$env:AWS_EC2_METADATA_DISABLED = 'true'
.venv\Scripts\aws sts get-caller-identity
.venv\Scripts\python scripts/aws_preflight.py --region $env:AWS_DEFAULT_REGION
```

Read/List probes are not proof of resource-creation permissions. An AccessDenied for listing is also not proof that invoking a known model is denied. Select a supported Converse model from the actual catalog, then explicitly test it:

```powershell
.venv\Scripts\python scripts/aws_preflight.py --region $env:AWS_DEFAULT_REGION --model-id YOUR_VERIFIED_MODEL_ID
```

The report captures the real service request ID, token usage and synthetic response without credentials. Inspect provider errors before choosing a different model/region. Model availability, marketplace subscription requirements and any Anthropic use-case requirement depend on the account. Never claim that catalog visibility proves invocation permission.

## Roles and deployment

The default template creates an execution role. If IAM role creation is denied, supply `ExistingLambdaRoleArn` with the actual lab-provided Lambda role ARN, only after checking its trust policy includes Lambda and it already grants logs and Bedrock permissions. The template does not modify this role. The deployment identity still needs `iam:PassRole`. If Bedrock is denied on that existing role and policy changes are forbidden, ask the instructor; no code can bypass that restriction.

For direct foundation models, supply the exact model ID and ARN. For inference profiles, supply the profile ARN in `BedrockModelArn` and all required underlying regional foundation-model ARNs in `BedrockAdditionalModelArns` (comma separated). With an existing role these parameters do not grant permissions; the existing policy must already allow the profile and underlying models.

```powershell
.venv\Scripts\sam validate --lint --template-file template.yaml
.venv\Scripts\sam build --template-file template.yaml
.venv\Scripts\sam deploy --guided --profile campuscare-lab --region $env:AWS_DEFAULT_REGION
```

Use stack name `campuscare-ai`, `UseMock=false`, verified model parameters, and the verified existing role if required. Local `sam build` needs Python 3.12, matching Lambda, or a working Docker setup with `--use-container`; the host Python 3.14 used for unit tests does not establish Lambda runtime compatibility.

Read stack outputs only after deployment succeeds:

```powershell
$stack = .venv\Scripts\aws cloudformation describe-stacks --stack-name campuscare-ai | ConvertFrom-Json
$values = @{}
$stack.Stacks[0].Outputs | ForEach-Object { $values[$_.OutputKey] = $_.OutputValue }
$env:VITE_API_BASE_URL = $values.ApiUrl
npm ci
npm run build
.venv\Scripts\aws s3 sync dist/ "s3://$($values.FrontendBucket)/" --exclude index.html --cache-control 'public,max-age=31536000,immutable'
.venv\Scripts\aws s3 cp dist/index.html "s3://$($values.FrontendBucket)/index.html" --cache-control no-cache --content-type text/html
.venv\Scripts\aws cloudfront create-invalidation --distribution-id $values.DistributionId --paths '/*'
.venv\Scripts\aws cloudfront wait distribution-deployed --id $values.DistributionId
.venv\Scripts\python scripts/verify_public.py --site $values.FrontendUrl --api $values.ApiUrl
```

The verification script updates PUBLIC_URL.txt only after HTTPS, CORS, five real-mode API paths and distinct advice pass. HTTP markers alone are not independent proof of Bedrock: keep the direct Converse preflight evidence as well. Test the site in a browser and on another device/network. Do not treat a successful CloudFormation stack as proof the frontend was uploaded.

If a create operation is denied, retain the CloudFormation failure resource type and error code. Report separately whether Lambda, API Gateway, S3, CloudFront, PassRole, and Bedrock succeeded or failed. Do not label all of AWS unsupported based on one denied operation. A Render mock demo is not AWS deployment.

## Submission evidence

Capture the public HTTPS address bar and application, two synthetic personalized responses, study plan, support resources and chat. Capture the successful stack and its outputs, and the model ID/request ID/token usage from real Converse. Keep credentials, account identifiers and real student concerns out of screenshots. Record unresolved checks honestly, including a separate-device test and expired-lab credential behavior. Screenshots must come from actual successful runs.

References: [Converse permission requirements](https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference.html), [model access](https://docs.aws.amazon.com/bedrock/latest/userguide/model-access.html), [inference profiles](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-profiles-use.html).
