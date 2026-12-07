# CampusCare AI — verified AWS deployment

Verified 7 December 2026 (Asia/Shanghai). This report supersedes previous pending-deployment reports.

## Public website

https://d3thkwn43ywr4g.cloudfront.net

API: https://cklaizcbu8.execute-api.ap-southeast-1.amazonaws.com/prod
AWS region: ap-southeast-1 (Singapore). Stack: campuscare-ai, CREATE_COMPLETE.

## What actually runs

React + TypeScript + Vite is hosted in a private S3 bucket behind CloudFront HTTPS with Origin Access Control. API Gateway invokes the Python 3.12 Lambda. Lambda invokes Amazon Bedrock Converse using apac.amazon.nova-micro-v1:0 with USE_MOCK=false and its own scoped execution role. No browser AWS credentials are used. Local temporary credentials were used for deployment only.

The frontend, check-in, study plan, personalized advice, support resources and chat were preserved. Fixes remove implicit Mock fallback, reject empty model output, limit SDK timeouts and outgoing chat history, support existing roles/inference-profile ARNs, and repair deployment workflow quoting. Dependency versions were retained.

## Real Bedrock evidence

Direct Converse request ID: 0cfa862f-cda5-447a-a7c7-9ab752103203.
Model: apac.amazon.nova-micro-v1:0. Input tokens: 31; output tokens: 180; total: 211. It generated a chemistry revision plan from synthetic Friday-exam/30-minute-evening context. This short probe stopped at its token limit and is invocation evidence, not a complete final plan.

The deployed website subsequently generated successful live responses for all five features. Two distinct academic scenarios returned different personalized advice. Public API responses and a real browser confirmed mock=false and provider=amazon-bedrock. Independent AWS request evidence and deployed Lambda configuration corroborate those markers.

## Checks completed

- TypeScript and Vite production build: PASS, frontend compiled with deployed API URL.
- Backend unit tests: 14 PASS, including Python 3.12.10. Unit tests use substitutes and are not counted as live AWS evidence.
- SAM validate --lint and SAM build: PASS.
- CloudFormation deployment: CREATE_COMPLETE; Lambda, API Gateway, IAM execution role, private S3, CloudFront and OAC created successfully.
- HTTPS frontend, CORS and five real-mode API paths: PASS.
- Browser: all four feature cards plus chat passed in Chromium; no page errors or Mock banner.
- Mobile viewport 390x844: no horizontal overflow; screenshot captured. This is viewport simulation, not a separate physical phone.
- Production malformed JSON, missing input, oversized input and excessive chat history: correctly returned HTTP 400.
- Production deterministic immediate-risk safeguard: PASS. This response is explicitly safety=true and is NOT claimed as generated Bedrock content.
- OPTIONS preflight: HTTP 200. Private S3 public-access block: all four flags true.

## Account restrictions and remaining checks

This is Elite Academy Innovation Sandbox, not the standard Learner Lab. LabRole is absent and was not needed; the application execution role was successfully created. The direct anthropic.claude-sonnet-5 request returned AccessDeniedException with a message that it is unavailable for this account. Nova Micro is verified available. None of the services required for this deployment was blocked.

A separate physical device/network access test remains for the user. The HTTPS site is public, but this report does not claim that manual test was performed. Sandbox expiry, budget enforcement or administrator cleanup can stop/delete the deployment; this is not permanent commercial hosting. Temporary local keys expire and must be refreshed for future deployment commands. Existing Lambda execution uses its AWS role rather than those local keys.

The site is a university prototype: no authentication, clinical certification, persistent student database or verified institution-specific phone directory is provided. Keyword safety detection has limits. Only synthetic concerns were used in captured tests. Bedrock outputs may contain plain-text Markdown or need further conversational refinement.

## Submission files

PUBLIC_URL.txt contains the verified URL. AWS_PREFLIGHT.json contains direct AWS request evidence; the public AWS_DEPLOYMENT.json contains a sanitized deployment summary (full stack/resource identifiers remain only in the local submission package); PUBLIC_TESTS.json contains live synthetic responses; LIVE_VALIDATION.json contains boundary/safety/configuration checks; MODEL_ACCESS.json records the available and unavailable models. screenshots contains actual rendered homepage, personalized responses, chat and mobile-view screenshots plus browser-tests.json.

Screenshots are actual website captures. They do not show the AWS console, address-bar chrome or a physical phone. If the teacher requires console screenshots, capture the successful campuscare-ai stack and Bedrock configuration manually while hiding credentials and personal information.

## Reproduce or update

See docs/LEARNER_LAB.md and docs/DEPLOYMENT.md. Configure temporary credentials through scripts/configure_lab.py, then set AWS_SHARED_CREDENTIALS_FILE and AWS_PROFILE locally. Preserve the source branch feature/campuscare-ai and keep PR #2 open unless the team chooses to merge. No credentials belong in Git or submission files. Do not deploy the Render Blueprint as a substitute for AWS: its configuration remains explicitly Mock.
