"""Run interactively on your computer; credentials never enter chat or Git."""
import configparser
import getpass
import os
from pathlib import Path

import boto3


def main():
    region = input("Learner Lab region (as shown in your lab): ").strip()
    if not region:
        raise SystemExit("Region is required.")
    key = getpass.getpass("Temporary AWS Access Key ID (hidden): ").strip()
    secret = getpass.getpass("Temporary AWS Secret Access Key (hidden): ").strip()
    token = getpass.getpass("Temporary AWS Session Token (hidden): ").strip()
    if not all((key, secret, token)):
        raise SystemExit("All three temporary credential fields are required.")
    # Validate before saving; never print SDK exception messages or credentials.
    try:
        session = boto3.Session(aws_access_key_id=key, aws_secret_access_key=secret,
                               aws_session_token=token, region_name=region)
        identity = session.client("sts").get_caller_identity()
    except Exception as exc:
        code = getattr(exc, "response", {}).get("Error", {}).get("Code", type(exc).__name__)
        raise SystemExit(f"STS failed: {code}. Nothing saved.") from None
    # Store outside the checkout, with Windows ACL restricted before writing.
    destination = Path(__file__).resolve().parents[2] / "private-aws"
    destination.mkdir(exist_ok=True, mode=0o700)
    if os.name == "nt":
        import subprocess
        sid = subprocess.check_output(["whoami", "/user", "/fo", "csv", "/nh"], text=True).strip().split(',')[-1].strip('"')
        subprocess.run(["icacls", str(destination), "/inheritance:r", "/grant:r", f"*{sid}:(OI)(CI)F"], check=True, stdout=subprocess.DEVNULL)
    credentials = destination / "credentials"
    config = configparser.RawConfigParser()
    config["campuscare-lab"] = {"aws_access_key_id": key, "aws_secret_access_key": secret,
                              "aws_session_token": token, "region": region}
    with credentials.open("w", encoding="utf-8") as stream:
        config.write(stream)
    credentials.chmod(0o600)
    print(f"STS verified. Account: {identity['Account']}; region: {region}")
    print(f"Saved restricted local credentials: {credentials}")
    print("Tell Codex only: credentials configured, and the region. Never send credentials.")


if __name__ == "__main__":
    main()
