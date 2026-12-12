#!/usr/bin/env python3
"""Regression coverage for the no-secret production eligibility gate."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import importlib.util
import json
from pathlib import Path
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
SCRIPT = ROOT / "scripts/verify_production_eligibility.py"
PROTECTED_WORKFLOW = REPO / ".github/workflows/protected-ansible-apply.yml"
PROMOTION_WORKFLOW = REPO / ".github/workflows/nutsnews-release-promotion.yml"
SCHEMA_CONTRACT_SCRIPT = REPO / "scripts/verify_production_schema_contract.mjs"
PREMERGE_PRODUCTION_WORKFLOW = REPO / ".github/workflows/nutsnews-premerge-production-vps-deploy.yml"
PRODUCTION_ANSIBLE_REQUIREMENTS = REPO / ".github/requirements/production-ansible.txt"
ANSIBLE_REQUIREMENTS = REPO / "ansible/requirements.yml"

spec = importlib.util.spec_from_file_location("verify_production_eligibility", SCRIPT)
assert spec and spec.loader
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)


DIGEST = "sha256:" + "a" * 64
OTHER_DIGEST = "sha256:" + "b" * 64
SOURCE_COMMIT = "c" * 40
INFRA_COMMIT = "d" * 40
BUILD_ID = "29454959927-1"
SOURCE_RUN_ID = "29454959927"
MIGRATION_HEAD = "20260713000000"
SCHEMA_VERSION = "20260712170000"
SUPABASE_PROJECT_REF = "mpqfulvvagyzqneiaqky"
DEPLOYMENT_ID = "stg-" + "e" * 24
CONFIG_GENERATION = f"staging-{DEPLOYMENT_ID}-{INFRA_COMMIT[:12]}"
NOW = datetime(2026, 7, 15, 12, 0, tzinfo=timezone.utc)


def manifest(digest: str = DIGEST, source_commit: str = SOURCE_COMMIT, build_id: str = BUILD_ID) -> str:
    return "\n".join(
        (
            "vps_service_foundation_nutsnews_app_enabled: true",
            "vps_service_foundation_nutsnews_app_staged_route_enabled: true",
            "vps_service_foundation_nutsnews_app_public_route_enabled: true",
            "vps_service_foundation_nutsnews_app_image_repo: ghcr.io/ramideltoro/nutsnews",
            f'vps_service_foundation_nutsnews_app_image_digest: "{digest}"',
            f'vps_service_foundation_nutsnews_app_source_commit: "{source_commit}"',
            f'vps_service_foundation_nutsnews_app_build_id: "{build_id}"',
            f'vps_service_foundation_nutsnews_app_config_generation: "production-{build_id}-{MIGRATION_HEAD}"',
            f'vps_service_foundation_nutsnews_app_migration_head: "{MIGRATION_HEAD}"',
            f'vps_service_foundation_nutsnews_app_schema_version: "{SCHEMA_VERSION}"',
            f'vps_service_foundation_nutsnews_app_supabase_project_ref: "{SUPABASE_PROJECT_REF}"',
            "vps_service_foundation_nutsnews_app_deployment_target: production-vps",
            'vps_service_foundation_nutsnews_app_last_known_good_digest: ""',
            "vps_service_foundation_nutsnews_app_secret_env_keys: []",
            "vps_service_foundation_nutsnews_app_required_secrets: []",
            "",
        )
    )


def record(**overrides: object) -> dict[str, object]:
    value: dict[str, object] = {
        "schema_version": "nutsnews.staging_qualification.v1",
        "predicate_type": "https://nutsnews.com/attestations/staging-qualification/v1",
        "result": "pass",
        "image": {"repository": "ghcr.io/ramideltoro/nutsnews", "digest": DIGEST},
        "source": {
            "repository": "ramideltoro/nutsnews",
            "commit": SOURCE_COMMIT,
            "build_id": BUILD_ID,
            "workflow_run_id": SOURCE_RUN_ID,
            "workflow_run_url": f"https://github.com/ramideltoro/nutsnews/actions/runs/{SOURCE_RUN_ID}",
            "migration_head": MIGRATION_HEAD,
            "schema_version": SCHEMA_VERSION,
            "supabase_project_ref": SUPABASE_PROJECT_REF,
        },
        "infra": {
            "repository": "ramideltoro/nutsnews-infra",
            "commit": INFRA_COMMIT,
            "config_generation": CONFIG_GENERATION,
        },
        "staging": {
            "deployment_id": DEPLOYMENT_ID,
            "github_deployment_id": 42,
            "target_hostname": "staging.nutsnews.com",
            "deploy_workflow_run_id": "123456789",
            "deploy_workflow_run_url": "https://github.com/ramideltoro/nutsnews-infra/actions/runs/123456789",
            "github_deployment_url": "https://api.github.com/repos/ramideltoro/nutsnews-infra/deployments/42",
            "github_deployment_status_url": "https://api.github.com/repos/ramideltoro/nutsnews-infra/deployments/42/statuses/1",
            "deployed_at": "2026-07-15T11:50:00Z",
            "pre_test_identity": {
                "checked_at": "2026-07-15T11:55:00Z",
                "target_hostname": "staging.nutsnews.com",
                "health_status": 200,
                "ready_status": 200,
                "source_commit": SOURCE_COMMIT,
                "build_id": BUILD_ID,
                "image_digest": DIGEST,
                "runtime_environment": "staging",
                "deployment_target": "vps-staging",
                "config_generation": CONFIG_GENERATION,
                "ready_code": "ready",
            },
            "post_test_identity": {
                "checked_at": "2026-07-15T11:58:00Z",
                "target_hostname": "staging.nutsnews.com",
                "health_status": 200,
                "ready_status": 200,
                "source_commit": SOURCE_COMMIT,
                "build_id": BUILD_ID,
                "image_digest": DIGEST,
                "runtime_environment": "staging",
                "deployment_target": "vps-staging",
                "config_generation": CONFIG_GENERATION,
                "ready_code": "ready",
            },
        },
        "test_suite": {"repository": "ramideltoro/nutsnews", "commit": SOURCE_COMMIT},
        "qualifier": {
            "repository": "ramideltoro/nutsnews-infra",
            "workflow": ".github/workflows/nutsnews-staging-qualification.yml",
            "commit": INFRA_COMMIT,
            "ref": "refs/heads/main",
            "workflow_ref": "ramideltoro/nutsnews-infra/.github/workflows/nutsnews-staging-qualification.yml@refs/heads/main",
            "run_id": "111222333",
            "run_attempt": "1",
            "run_url": "https://github.com/ramideltoro/nutsnews-infra/actions/runs/111222333",
        },
        "evidence_urls": {
            "source_workflow_run": f"https://github.com/ramideltoro/nutsnews/actions/runs/{SOURCE_RUN_ID}",
            "staging_deploy_workflow_run": "https://github.com/ramideltoro/nutsnews-infra/actions/runs/123456789",
            "qualifier_workflow_run": "https://github.com/ramideltoro/nutsnews-infra/actions/runs/111222333",
        },
        "timing": {
            "started_at": "2026-07-15T11:55:00Z",
            "completed_at": "2026-07-15T11:58:00Z",
            "expires_at": "2026-07-16T11:58:00Z",
            "ttl_hours": 24,
        },
        "invalidated_by": ["staging redeploy", "infra config revision", "required test-suite revision", "qualification expiration"],
        "required_suites": [
            {"name": name, "required": True, "result": "pass", "duration_seconds": 0.1}
            for name in (
                "cloudflare-access-and-runtime-identity",
                "github-staging-deployment-identity",
                "existing-deployment-smoke",
                "isolated-staging-synthetic-write",
                "bounded-http-auth-contact-security",
                "bounded-chromium-accessibility",
                "unconditional-fixture-cleanup",
            )
        ],
    }
    value.update(overrides)
    return value


def verified(record_value: dict[str, object] | None = None, *, cert: dict[str, str] | None = None) -> list[dict[str, object]]:
    predicate = record_value or record()
    certificate = {
        "sourceRepositoryURI": "https://github.com/ramideltoro/nutsnews-infra",
        "sourceRepositoryRef": "refs/heads/main",
        "buildSignerURI": "https://github.com/ramideltoro/nutsnews-infra/.github/workflows/nutsnews-staging-qualification.yml@refs/heads/main",
    }
    certificate.update(cert or {})
    return [
        {
            "verificationResult": {
                "signature": {"certificate": certificate},
                "statement": {
                    "subject": [
                        {
                            "name": "ghcr.io/ramideltoro/nutsnews",
                            "digest": {"sha256": DIGEST.removeprefix("sha256:")},
                        }
                    ],
                    "predicate": predicate,
                },
            }
        }
    ]


def deployments(*, digest: str = DIGEST, deployment_id: str = DEPLOYMENT_ID, newer: bool = False) -> list[dict[str, object]]:
    deployment = {
        "id": 42,
        "environment": "staging",
        "created_at": "2026-07-15T11:50:00Z",
        "payload": {
            "deployment_id": deployment_id,
            "target_hostname": "staging.nutsnews.com",
            "image_repository": "ghcr.io/ramideltoro/nutsnews",
            "requested_digest": digest,
            "source_repository": "ramideltoro/nutsnews",
            "source_commit": SOURCE_COMMIT,
            "build_id": BUILD_ID,
            "source_workflow_run_id": SOURCE_RUN_ID,
            "migration_head": MIGRATION_HEAD,
            "schema_version": SCHEMA_VERSION,
            "supabase_project_ref": SUPABASE_PROJECT_REF,
            "infra_commit": INFRA_COMMIT,
            "config_generation": CONFIG_GENERATION,
            "github_run_id": "123456789",
        },
        "statuses": [{"state": "success", "created_at": "2026-07-15T11:51:00Z"}],
    }
    if not newer:
        return [deployment]
    return [
        {
            **deployment,
            "id": 43,
            "created_at": "2026-07-15T12:01:00Z",
            "payload": {**deployment["payload"], "deployment_id": "stg-" + "f" * 24},
            "statuses": [{"state": "success", "created_at": "2026-07-15T12:01:00Z"}],
        },
        deployment,
    ]


def expect_reject(label: str, operation) -> None:
    try:
        operation()
    except (module.EligibilityError, module.staging_qualification.QualificationError):
        return
    raise AssertionError(f"{label} must be rejected.")


expected = {
    "source_commit": SOURCE_COMMIT,
    "image_digest": DIGEST,
    "build_id": BUILD_ID,
    "source_workflow_run_id": SOURCE_RUN_ID,
    "migration_head": MIGRATION_HEAD,
    "schema_version": SCHEMA_VERSION,
    "supabase_project_ref": SUPABASE_PROJECT_REF,
}

selected = module.select_record(verified(), expected, deployments(), lambda deployment: deployment["statuses"], now=NOW)
assert selected["staging"]["deployment_id"] == DEPLOYMENT_ID

expect_reject("missing attestation", lambda: module.select_record([], expected, deployments(), lambda deployment: deployment["statuses"], now=NOW))
expect_reject("wrong digest", lambda: module.select_record(verified(), {**expected, "image_digest": OTHER_DIGEST}, deployments(), lambda deployment: deployment["statuses"], now=NOW))
expect_reject("wrong source", lambda: module.select_record(verified(), {**expected, "source_commit": "1" * 40}, deployments(), lambda deployment: deployment["statuses"], now=NOW))
expect_reject("wrong build", lambda: module.select_record(verified(), {**expected, "build_id": "1-2"}, deployments(), lambda deployment: deployment["statuses"], now=NOW))
expect_reject("wrong source workflow", lambda: module.select_record(verified(), {**expected, "source_workflow_run_id": "1"}, deployments(), lambda deployment: deployment["statuses"], now=NOW))
expect_reject("wrong migration head", lambda: module.select_record(verified(), {**expected, "migration_head": "20260714000000"}, deployments(), lambda deployment: deployment["statuses"], now=NOW))
expect_reject("wrong schema version", lambda: module.select_record(verified(), {**expected, "schema_version": "20260714000000"}, deployments(), lambda deployment: deployment["statuses"], now=NOW))
expect_reject("wrong Supabase project ref", lambda: module.select_record(verified(), {**expected, "supabase_project_ref": "aaaaaaaaaaaaaaaaaaaa"}, deployments(), lambda deployment: deployment["statuses"], now=NOW))
expect_reject("wrong issuer", lambda: module.select_record(verified(cert={"sourceRepositoryURI": "https://github.com/ramideltoro/nutsnews"}), expected, deployments(), lambda deployment: deployment["statuses"], now=NOW))
expect_reject("wrong ref", lambda: module.select_record(verified(cert={"sourceRepositoryRef": "refs/heads/feature"}), expected, deployments(), lambda deployment: deployment["statuses"], now=NOW))
expect_reject("expired", lambda: module.select_record(verified(), expected, deployments(), lambda deployment: deployment["statuses"], now=NOW + timedelta(hours=25)))
expect_reject("tampered json", lambda: module.select_record(verified({**record(), "result": "fail"}), expected, deployments(), lambda deployment: deployment["statuses"], now=NOW))
expect_reject("skipped suite", lambda: module.select_record(verified({**record(), "required_suites": [{"name": "suite", "required": True, "result": "skip"}]}), expected, deployments(), lambda deployment: deployment["statuses"], now=NOW))
expect_reject("stale staging", lambda: module.select_record(verified(), expected, deployments(digest=OTHER_DIGEST), lambda deployment: deployment["statuses"], now=NOW))
expect_reject("superseded", lambda: module.select_record(verified(), expected, deployments(newer=True), lambda deployment: deployment["statuses"], now=NOW))

with tempfile.TemporaryDirectory() as temporary:
    previous = Path(temporary) / "previous.yml"
    current = Path(temporary) / "current.yml"
    previous.write_text(manifest(), encoding="utf-8")
    current.write_text(manifest(), encoding="utf-8")
    assert module.manifest_release_changed(previous, current) is False
    current.write_text(manifest(digest=OTHER_DIGEST), encoding="utf-8")
    assert module.manifest_release_changed(previous, current) is True

protected_workflow = PROTECTED_WORKFLOW.read_text(encoding="utf-8")
promotion_workflow = PROMOTION_WORKFLOW.read_text(encoding="utf-8")
schema_contract_script = SCHEMA_CONTRACT_SCRIPT.read_text(encoding="utf-8")
premerge_production_workflow = PREMERGE_PRODUCTION_WORKFLOW.read_text(encoding="utf-8")
production_ansible_requirements = PRODUCTION_ANSIBLE_REQUIREMENTS.read_text(encoding="utf-8")
ansible_requirements = ANSIBLE_REQUIREMENTS.read_text(encoding="utf-8")

for required in (
    "verify-production-eligibility:",
    "environment: production-vps",
    "needs: [verify-production-eligibility, audit-production-vps-policy]",
    "release_source_workflow_run_id:",
    "release_deployment_id:",
    "release_manifest_mode:",
    "premerge_candidate",
    "--skip-manifest-verify",
    "gh attestation verify",
    "verify_production_eligibility.py verify",
    "verify_production_eligibility.py check-no-release",
    "attestations: read",
    "deployments: read",
):
    assert required in protected_workflow, f"Protected apply missing eligibility guardrail: {required}"

assert protected_workflow.index("verify-production-eligibility:") < protected_workflow.index("environment: production-vps")
assert "production-vps" not in protected_workflow.split("verify-production-eligibility:", 1)[1].split("baseline:", 1)[0]
assert "NUTSNEWS_VPS_SSH_PRIVATE_KEY" not in protected_workflow.split("verify-production-eligibility:", 1)[1].split("baseline:", 1)[0]
assert "NUTSNEWS_INFRA_RELEASE_TOKEN" not in protected_workflow

assert production_ansible_requirements == "ansible-core==2.21.2\n"
for required in (
    "  - name: ansible.posix\n    version: 2.2.2",
    "  - name: community.general\n    version: 13.2.0",
):
    assert required in ansible_requirements, f"Protected apply Ansible collection cache requires pinned collection input: {required}"

production_ansible_setup = protected_workflow.split("- name: Set up Python with pip cache", 1)[1].split(
    "- name: Validate required environment secrets",
    1,
)[0]
for required in (
    "actions/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1",
    'python-version: "3.13"',
    "cache: pip",
    "cache-dependency-path: .github/requirements/production-ansible.txt",
    "actions/cache@55cc8345863c7cc4c66a329aec7e433d2d1c52a9",
    "id: production_ansible_venv",
    "path: .venv/production-ansible",
    "steps.setup_python.outputs.python-version",
    "hashFiles('.github/requirements/production-ansible.txt')",
    "steps.production_ansible_venv.outputs.cache-hit != 'true'",
    "id: production_ansible_collections",
    "path: .ansible/collections",
    "hashFiles('ansible/requirements.yml')",
    "steps.production_ansible_collections.outputs.cache-hit != 'true'",
    "ANSIBLE_COLLECTIONS_PATH: ${{ github.workspace }}/.ansible/collections",
    '--collections-path "$GITHUB_WORKSPACE/.ansible/collections"',
):
    assert required in production_ansible_setup, f"Protected apply Ansible cache setup is missing {required}"

for forbidden in (
    "$RUNNER_TEMP",
    "$HOME/.ssh",
    "secrets.",
    "NUTSNEWS_VPS_SSH_PRIVATE_KEY",
    "NUTSNEWS_VPS_KNOWN_HOSTS",
    "NUTSNEWS_VPS_ADMIN_AUTHORIZED_KEYS_JSON",
    "NUTSNEWS_VERCEL_TOKEN",
    "NUTSNEWS_VERCEL_PROJECT_ID",
    "NUTSNEWS_VERCEL_TEAM_ID",
):
    assert forbidden not in production_ansible_setup, f"Protected apply Ansible cache setup must not touch protected material: {forbidden}"

assert protected_workflow.index("Set up Python with pip cache") < protected_workflow.index("Validate required environment secrets")
assert protected_workflow.index("Cache production Ansible Galaxy collections") < protected_workflow.index(
    "Validate required environment secrets"
)
assert "python3 -m pip install --user ansible-core" not in protected_workflow

for required in (
    "repository_dispatch:",
    "nutsnews-production-vps-release",
    "repository_dispatch client_payload must not exceed 10 top-level keys",
    "nutsnews.premerge.production_vps.v1",
    "release_manifest_mode=premerge_candidate",
    "--field enable_staging_access=true",
    "release_deployment_id",
    "gh workflow run protected-ansible-apply.yml",
    "gh run watch \"$run_id\"",
    "environment: production-vps",
):
    assert required in premerge_production_workflow or required in protected_workflow, (
        f"Pre-merge production workflow missing guardrail: {required}"
    )

assert "environment: production-vps" not in premerge_production_workflow, (
    "The repository_dispatch preflight must not attach production secrets directly."
)
assert premerge_production_workflow.index("Validate pre-merge production candidate payload") < premerge_production_workflow.index(
    "protected-ansible-apply.yml"
)

for required in (
    "workflow_run:",
    "Qualify Verified NutsNews Staging Candidate",
    "workflow_dispatch:",
    "Verify staging qualification attestation is current",
    "gh attestation verify",
    "verify_production_eligibility.py verify",
    "Verify production Supabase schema contract",
    "NUTSNEWS_INFRA_RELEASE_TOKEN",
    "Deploy Vercel and Netlify before VPS promotion",
    "nutsnews-hosted-production-release",
    "STAGING_DEPLOYMENT_ID",
    "QUALIFICATION_RUN_ID",
    'release_kind: "release"',
    "NUTSNEWS_APP_RELEASE_TOKEN",
):
    assert required in promotion_workflow, f"Promotion workflow missing staging-first guardrail: {required}"

assert "production-supabase-migration.yml" in schema_contract_script, (
    "Production schema verifier must retain the reviewed migration recovery workflow."
)

assert "repository_dispatch:" not in promotion_workflow
assert "nutsnews-production-release" not in promotion_workflow
assert "Pause direct production release dispatch" not in promotion_workflow
assert "nutsnews-production-release is paused" not in promotion_workflow
assert "environment: production-vps" not in promotion_workflow
assert "await verifyHealth(deploymentUrl)" not in promotion_workflow
assert promotion_workflow.index("Verify staging qualification attestation is current") < promotion_workflow.index(
    "NUTSNEWS_INFRA_RELEASE_TOKEN"
)
assert (
    promotion_workflow.index("Verify staging qualification attestation is current")
    < promotion_workflow.index("nutsnews-hosted-production-release")
    < promotion_workflow.index("gh workflow run protected-ansible-apply.yml")
)

print("Production eligibility gate guardrails passed.")
