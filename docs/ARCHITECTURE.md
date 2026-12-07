# Architecture and implementation notes

```text
Browser (React/Vite, static)
   ├── HTTPS CloudFront → private S3 origin
   └── HTTPS API Gateway REST → Python Lambda
                                  └── Bedrock Converse API
```

All five API paths share one Lambda handler to fit a small sandbox deployment. The Lambda validates JSON and text lengths, maintains chat history only in the request, responds with no message persistence, and uses Bedrock Converse when a model ID is configured. Bedrock failures return an error; they do not silently fall back to sample content. Sample responses are enabled only by `USE_MOCK=true` or absent model configuration and return an explicit `mock` flag.

SAM provisions API Gateway, Lambda, a private S3 bucket, CloudFront OAC, and HTTPS distribution. The Lambda's Bedrock permission is limited to the `bedrock:InvokeModel` action, though resource scoping to a verified model ARN should be tightened before production. The initial API CORS origin is wildcard and must be set to the deployed site origin before public launch. No custom domain, WAF, throttling, user authentication, or conversation persistence is configured.

Safety handling catches a small set of urgent phrases and returns generic emergency guidance before AI inference. Phrase matching is incomplete and cannot determine clinical severity. The application explicitly says it is not professional care and does not publish unverified contact numbers.
