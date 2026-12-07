"""Read-only AWS probes; optional real Converse probe with synthetic input."""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import boto3
from botocore.config import Config


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--region", required=True)
    parser.add_argument("--profile", default="campuscare-lab")
    parser.add_argument("--model-id")
    parser.add_argument("--output", default="submission/AWS_PREFLIGHT.json")
    args = parser.parse_args()
    session = boto3.Session(profile_name=args.profile, region_name=args.region)
    report = {"time": datetime.now(timezone.utc).isoformat(), "region": args.region, "checks": {}}

    def probe(name, service, operation, **kwargs):
        try:
            result = getattr(session.client(service, config=Config(connect_timeout=5, read_timeout=25, retries={"total_max_attempts":1})), operation)(**kwargs)
            report["checks"][name] = {"status": "PASS", "request_id": result.get("ResponseMetadata", {}).get("RequestId")}
            return result
        except Exception as exc:
            code = getattr(exc, "response", {}).get("Error", {}).get("Code", type(exc).__name__)
            report["checks"][name] = {"status": "FAILED", "code": code}
            return None

    if not probe("sts", "sts", "get_caller_identity"):
        print(json.dumps(report, indent=2))
        return 1
    models = probe("bedrock_catalog", "bedrock", "list_foundation_models", byOutputModality="TEXT")
    if models:
        report["model_candidates_not_verified"] = [m["modelId"] for m in models["modelSummaries"] if "ON_DEMAND" in m.get("inferenceTypesSupported", [])]
    probe("cloudformation_list", "cloudformation", "list_stacks", StackStatusFilter=["CREATE_COMPLETE", "UPDATE_COMPLETE"])
    probe("lambda_list", "lambda", "list_functions", MaxItems=1)
    probe("api_gateway_list", "apigateway", "get_rest_apis", limit=1)
    probe("s3_list", "s3", "list_buckets")
    probe("cloudfront_list", "cloudfront", "list_distributions", MaxItems="1")
    probe("lab_role_read", "iam", "get_role", RoleName="LabRole")
    if report["checks"]["lab_role_read"].get("code") == "NoSuchEntity":
        report["checks"]["lab_role_read"].update(status="NOT_PRESENT", note="LabRole is optional; Innovation Sandbox need not supply one.")
    if args.model_id:
        result = probe("real_converse", "bedrock-runtime", "converse", modelId=args.model_id,
                       system=[{"text": "Give concise practical university study advice."}],
                       messages=[{"role": "user", "content": [{"text": "My chemistry exam is Friday. I have 30 minutes each evening. Suggest a realistic plan mentioning chemistry and Friday."}]}],
                       inferenceConfig={"maxTokens":180, "temperature":0.2})
        if result:
            report["checks"]["real_converse"].update({"model_id":args.model_id, "usage": result.get("usage"), "response": result.get("output"), "stop_reason":result.get("stopReason")})
    report["limitation"] = "List/Get success does not establish Create/PassRole permissions. Deployment and website tests remain required. A model catalog listing does not prove invocation access."
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return int(any(c["status"] == "FAILED" for c in report["checks"].values()))


if __name__ == "__main__":
    sys.exit(main())
