# CampusCare AI AWS — Final implementation report

## Project overview

CampusCare AI is a student support companion that preserves the PartyRock concept: students can describe a challenge and receive an urgency check, manageable study plan, practical advice, general support-resource guidance, or an empathetic chat. It is not a clinical service and does not diagnose.

## Architecture

The React/TypeScript/Vite browser client calls five API Gateway REST paths handled by a Python 3.12 Lambda. The Lambda uses Amazon Bedrock Converse when a verified model ID is configured; otherwise it uses explicitly marked sample responses. SAM defines a private S3 origin and CloudFront HTTPS distribution with Origin Access Control. Messages are handled in memory and are not persisted by the application.

## Eight original feature areas

| Feature | Implementation | Verification |
|---|---|---|
| Welcome, purpose, and disclaimer | CampusCare branded landing page and non-clinical safety disclaimer | IMPLEMENTED, NOT VERIFIED in browser |
| Student problem check-in | Required primary concern input with a 4,000-character bound | IMPLEMENTED; backend validation tested |
| Optional academic and personal context | Separate optional form fields with bounds | IMPLEMENTED, NOT VERIFIED in browser |
| Severity detection | Low/Medium/High response prompt and deterministic urgent-risk path | Mock route and urgent-risk handling tested; real AI unverified |
| Weekly study plan | Weekday plan prompt with realistic blocks and breaks | Mock route tested; real AI unverified |
| Personalized advice | Four-step supportive advice prompt | Mock route tested; real AI unverified |
| Safety and campus resources | Generic verified-source guidance, no fabricated numbers or campus contacts | Mock route tested; institution-specific contacts unavailable |
| Crisis support chat | Contextual history request, bounded conversation, urgent-risk path | Mock chat tested; browser and real AI unverified |

## Backend and frontend

Backend routes: `POST /api/severity`, `/api/weekly-plan`, `/api/advice`, `/api/resources`, and `/api/chat`. Validation bounds text, checks required fields, validates history, handles unknown paths, returns clear errors, and keeps message bodies out of application logs. Bedrock failures return an error instead of fake fallback output.

The frontend provides a responsive TypeScript single-page interface with support cards, response display, chat, loading states, field validation, connection errors, privacy notice, and a visible demo-mode badge when the backend response declares mock mode. Node/npm was not installed in the provided environment, so neither TypeScript checking nor an actual Vite build could be run here.

## AWS and security

The SAM template contains API Gateway, Lambda, private S3, CloudFront, scoped `bedrock:InvokeModel` permission, environment configuration, CORS scoped to the CloudFront distribution, and HTTPS redirect. The IAM resource is the configured model ARN (or a foundation-model ARN built from the configured ID). No AWS credentials are present in source. The current code does not add authentication, throttling/WAF, persistent storage, or compliance certification. Keyword safety detection is incomplete and must not be treated as a crisis-monitoring system.

## Test results

| Command | Result | Scope |
|---|---|---|
| `PYTHONPYCACHEPREFIX=/tmp/campuscare-pycache python3 -m py_compile backend/app.py backend/test_app.py` | PASS | Python syntax compilation |
| `python3 -m unittest discover -s backend -p 'test_*.py'` | PASS, 11 tests | Mock routes, chat contract, malformed JSON, input/history validation, unknown route, urgent-risk checks across fields/history, Bedrock failure handling |
| Ruby Psych YAML parse of `template.yaml` and `.github/workflows/ci.yml` | PASS | YAML syntax only; does not replace SAM validation |
| `npm install --ignore-scripts --fetch-retries=0 --fetch-timeout=15000` | BLOCKED | The bundled npm CLI failed TLS verification for `registry.npmjs.org` (`UNABLE_TO_VERIFY_LEAF_SIGNATURE`); package installation was not completed |
| `npm run typecheck` | NOT RUN | Dependencies could not be installed |
| `npm run build` | NOT RUN | Dependencies could not be installed, so the TypeScript/Vite build could not run |
| `sam validate --lint` | NOT RUN | SAM CLI absent |
| Real Bedrock test | BLOCKED | No AWS identity/model access verified |
| AWS deploy / HTTPS check | BLOCKED | No AWS session/role available; no resources created |
| AWS console model-catalog inspection | BLOCKED | The existing Bedrock console tab was signed out in `ap-southeast-1`; it could not retrieve the model list |
| GitHub repository inspection | VERIFIED | Signed-in GitHub page confirmed the target repository was empty and owned by the user |
| GitHub README commit | VERIFIED | A README-only commit was created on `main` through the signed-in browser |
| GitHub source publication | BLOCKED | Local branch `codex/campuscare-complete` includes the remote README commit and full project, but Git push has no HTTPS credentials. Browser upload requires enabling Chrome's extension access to file URLs. The application source has not been published. |

The Python suite ran successfully with the available Python 3.9 runtime; AWS Lambda is configured for Python 3.12. Mock tests do not verify real Bedrock integration. The tests include a mocked Bedrock failure path but do not call AWS.

## Installation and deployment

See [installation instructions](docs/INSTALLATION.md) and [AWS deployment instructions](docs/DEPLOYMENT.md). CI validates pushes and pull requests. AWS deployment is a manual workflow action with an explicit opt-in because it provisions potentially billable resources.

## Deployment status and limitations

The source and deployment scaffold are implemented locally. No AWS resources were deployed, no public application URL exists, no real Bedrock response was verified, and no GitHub commit or push was made. The exact competition brief/deadline and university-specific support contacts were not available in the project workspace. The Node installation attempt failed because Homebrew's system directories are not writable. GitHub publishing still needs a working credential transport in this shell (or browser upload flow).

## Final status

**Overall: IMPLEMENTED LOCALLY; deployment and full source publication remain blocked.** The backend mock suite is verified. GitHub currently contains the README only; the application files remain in the local commit. Frontend behavior/build, AWS SAM validation, Bedrock access, cloud deployment, and public URL are not verified. No claim of production readiness or regulatory compliance is made.
