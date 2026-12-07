"""Verify deployed HTTPS endpoints with synthetic inputs; no mock success allowed."""
import argparse
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", required=True)
    parser.add_argument("--api", required=True)
    args = parser.parse_args()
    if not all(url.startswith("https://") for url in (args.site, args.api)):
        raise SystemExit("Both URLs must use HTTPS.")
    report = {"time": datetime.now(timezone.utc).isoformat(), "site":args.site, "api":args.api, "checks":[]}
    with urllib.request.urlopen(args.site, timeout=40) as response:
        if response.status != 200 or not response.url.startswith("https://") or b'<div id="root"' not in response.read():
            raise SystemExit("Frontend verification failed.")
    report["checks"].append({"frontend":"PASS"})
    samples = [{"problem":"Chemistry exam Friday", "academic":"30 minutes each evening"},
               {"problem":"History essay due Tuesday", "academic":"Two hours on Sunday"}]
    responses = []
    for route in ("severity", "weekly-plan", "advice", "resources", "chat"):
        for sample in samples if route == "advice" else samples[:1]:
            payload = dict(sample)
            if route == "chat":
                payload.update(message="Help me choose my first revision task", history=[])
            request = urllib.request.Request(args.api.rstrip('/') + '/api/' + route,
                data=json.dumps(payload).encode(), headers={"Content-Type":"application/json", "Origin":args.site.rstrip('/')})
            with urllib.request.urlopen(request, timeout=40) as response:
                data = json.load(response)
                if response.headers.get("Access-Control-Allow-Origin") != args.site.rstrip('/'):
                    raise SystemExit("CORS origin does not match frontend.")
            if data.get("mock") is not False or data.get("provider") != "amazon-bedrock" or data.get("safety") or not data.get("response", "").strip():
                raise SystemExit(f"{route}: response is not a successful Bedrock path.")
            report["checks"].append({"route":route, "input":sample, "response":data})
            if route == "advice":
                responses.append(data["response"])
    if responses[0] == responses[1]:
        raise SystemExit("Different inputs returned identical advice. Investigate before claiming personalization.")
    report["limitation"] = "HTTP checks do not replace browser interaction, a separate-device test, or direct AWS Converse request evidence."
    Path("submission/PUBLIC_TESTS.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    Path("submission/PUBLIC_URL.txt").write_text(args.site.rstrip('/') + '\nVerified HTTPS and five real-mode API paths: ' + report["time"] + '\n', encoding="utf-8")
    print("PASS: HTTPS, CORS, five AI routes, differing advice; submission files updated.")


if __name__ == "__main__":
    main()
