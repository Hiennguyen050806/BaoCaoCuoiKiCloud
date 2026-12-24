#!/usr/bin/env python3
"""
Validate CloudFormation templates in infra/ against syntax and AWS Learner Lab guardrails:
  1. Valid YAML with CloudFormation intrinsic functions (!Ref, !Sub, !GetAtt, !Not, !Equals, ...)
  2. No custom IAM Role/User/Policy creation (must reuse pre-existing LabRole)
  3. Mandatory Project and Owner tags on taggable resources
  4. Lambda inline ZipFile <= 4096 bytes, valid Python syntax, and uses LabRole
  5. CloudWatch Metric Math Alarm rules (exactly one ReturnData=true)
  6. CloudWatch Dashboard JSON validity (after substituting ${...} template placeholders)
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml


FORBIDDEN_IAM_TYPES = {
    "AWS::IAM::Role",
    "AWS::IAM::User",
    "AWS::IAM::Group",
    "AWS::IAM::AccessKey",
    "AWS::IAM::InstanceProfile",
}

TAGGABLE_RESOURCE_TYPES = {
    "AWS::S3::Bucket",
    "AWS::SNS::Topic",
    "AWS::Lambda::Function",
    "AWS::Logs::LogGroup",
    "AWS::CloudWatch::Alarm",
    "AWS::CloudWatch::CompositeAlarm",
    "AWS::SSM::Parameter",
}

MAP_TAG_RESOURCE_TYPES = {
    "AWS::SSM::Parameter",
}

REQUIRED_TAGS = {"Project", "Owner"}


class CloudFormationLoader(yaml.SafeLoader):
    """YAML SafeLoader that supports CloudFormation short-form intrinsic tags."""


def _cfn_tag_constructor(loader: yaml.SafeLoader, suffix: str, node: yaml.Node):
    if isinstance(node, yaml.ScalarNode):
        return {f"Fn::{suffix}" if suffix != "Ref" else "Ref": loader.construct_scalar(node)}
    if isinstance(node, yaml.SequenceNode):
        return {f"Fn::{suffix}": loader.construct_sequence(node)}
    return {f"Fn::{suffix}": loader.construct_mapping(node)}


CloudFormationLoader.add_multi_constructor("!", _cfn_tag_constructor)


def _extract_sub_string(value) -> str | None:
    if isinstance(value, str):
        return value
    if isinstance(value, dict) and "Fn::Sub" in value:
        sub = value["Fn::Sub"]
        if isinstance(sub, str):
            return sub
        if isinstance(sub, list) and sub and isinstance(sub[0], str):
            return sub[0]
    return None


def validate_template(path: Path) -> list[str]:
    errors: list[str] = []
    try:
        with path.open("r", encoding="utf-8") as fh:
            doc = yaml.load(fh, Loader=CloudFormationLoader)
    except yaml.YAMLError as exc:
        return [f"{path}: YAML syntax error: {exc}"]

    if not isinstance(doc, dict):
        return [f"{path}: Template root must be a YAML mapping."]

    if "AWSTemplateFormatVersion" not in doc:
        errors.append(f"{path}: Missing AWSTemplateFormatVersion.")

    resources = doc.get("Resources")
    if not isinstance(resources, dict) or not resources:
        errors.append(f"{path}: Missing or empty Resources section.")
        return errors

    for logical_id, res in resources.items():
        if not isinstance(res, dict):
            errors.append(f"{path}: Resource '{logical_id}' must be a mapping.")
            continue

        res_type = res.get("Type", "")
        props = res.get("Properties", {}) or {}

        if res_type in FORBIDDEN_IAM_TYPES:
            errors.append(
                f"{path}: Resource '{logical_id}' uses forbidden type '{res_type}' "
                f"(AWS Learner Lab requires reusing pre-existing LabRole)."
            )

        if res_type in TAGGABLE_RESOURCE_TYPES:
            tags = props.get("Tags")
            if res_type in MAP_TAG_RESOURCE_TYPES:
                if not isinstance(tags, dict):
                    errors.append(
                        f"{path}: Resource '{logical_id}' ({res_type}) must define Tags as a key-value map."
                    )
                    tag_keys = set()
                else:
                    tag_keys = set(tags.keys())
            else:
                tags_list = tags or []
                tag_keys = {t.get("Key") for t in tags_list if isinstance(t, dict)}
            missing = REQUIRED_TAGS - tag_keys
            if missing:
                errors.append(
                    f"{path}: Resource '{logical_id}' ({res_type}) missing required tags: {sorted(missing)}."
                )

        if res_type == "AWS::Lambda::Function":
            role_str = _extract_sub_string(props.get("Role")) or ""
            if "LabRole" not in role_str:
                errors.append(
                    f"{path}: Lambda '{logical_id}' Role must reference Learner Lab LabRole (got: {role_str!r})."
                )
            zip_code = (props.get("Code") or {}).get("ZipFile")
            if isinstance(zip_code, str):
                byte_len = len(zip_code.encode("utf-8"))
                if byte_len > 4096:
                    errors.append(
                        f"{path}: Lambda '{logical_id}' ZipFile exceeds 4096-byte CloudFormation limit ({byte_len} bytes)."
                    )
                try:
                    compile(zip_code, f"{path}:{logical_id}:ZipFile", "exec")
                except SyntaxError as exc:
                    errors.append(f"{path}: Lambda '{logical_id}' ZipFile Python syntax error: {exc}")

        if res_type == "AWS::CloudWatch::Alarm" and "Metrics" in props:
            metrics = props["Metrics"] or []
            return_true = [m.get("Id") for m in metrics if isinstance(m, dict) and m.get("ReturnData") is True]
            if len(return_true) != 1:
                errors.append(
                    f"{path}: Alarm '{logical_id}' with Metric Math must have exactly 1 ReturnData=true (found {return_true})."
                )
            for forbidden in ("MetricName", "Namespace", "Statistic", "Period"):
                if forbidden in props:
                    errors.append(
                        f"{path}: Alarm '{logical_id}' cannot combine top-level '{forbidden}' with 'Metrics'."
                    )

        if res_type == "AWS::CloudWatch::Dashboard":
            if "Tags" in props:
                errors.append(f"{path}: AWS::CloudWatch::Dashboard '{logical_id}' does not support Tags property.")
            body_raw = _extract_sub_string(props.get("DashboardBody"))
            if body_raw is None:
                errors.append(f"{path}: Dashboard '{logical_id}' missing string/Fn::Sub DashboardBody.")
            else:
                # Replace numeric-looking placeholders with 500 and others with dummy strings for JSON check
                substituted = re.sub(r"\$\{LatencyThresholdMs\}", "500", body_raw)
                substituted = re.sub(r"\$\{[^}]+\}", "placeholder", substituted)
                try:
                    parsed = json.loads(substituted)
                    if "widgets" not in parsed or not isinstance(parsed["widgets"], list):
                        errors.append(f"{path}: Dashboard '{logical_id}' JSON missing 'widgets' list.")
                except json.JSONDecodeError as exc:
                    errors.append(f"{path}: Dashboard '{logical_id}' invalid DashboardBody JSON: {exc}")

    return errors


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    infra_dir = repo_root / "infra"
    templates = sorted(list(infra_dir.glob("*.yaml")) + list(infra_dir.glob("*.yml")))

    if not templates:
        print("ERROR: No CloudFormation templates found in infra/", file=sys.stderr)
        return 1

    all_errors: list[str] = []
    for tpl in templates:
        tpl_errors = validate_template(tpl)
        if tpl_errors:
            all_errors.extend(tpl_errors)
        else:
            print(f"[PASS] {tpl.relative_to(repo_root)} (syntax + LabRole + tags + alarms + dashboard JSON)")

    if all_errors:
        for err in all_errors:
            print(f"[FAIL] {err}", file=sys.stderr)
        return 1

    print(f"Validated {len(templates)} CloudFormation template(s) successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
