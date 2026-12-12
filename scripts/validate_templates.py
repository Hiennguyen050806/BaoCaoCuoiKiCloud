#!/usr/bin/env python3
"""
Validate CloudFormation templates in infra/ against syntax and AWS Learner Lab guardrails:
  1. Valid YAML with CloudFormation intrinsic functions (!Ref, !Sub, !GetAtt, !Not, !Equals, ...)
  2. No custom IAM Role/User/Policy creation (must reuse pre-existing LabRole)
  3. Mandatory Project and Owner tags on taggable resources (S3 Bucket, SNS Topic, etc.)
"""

from pathlib import Path
import sys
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
    "AWS::CloudWatch::Alarm",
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
        if res_type in FORBIDDEN_IAM_TYPES:
            errors.append(
                f"{path}: Resource '{logical_id}' uses forbidden type '{res_type}' "
                f"(AWS Learner Lab requires reusing pre-existing LabRole)."
            )

        if res_type in TAGGABLE_RESOURCE_TYPES:
            props = res.get("Properties", {}) or {}
            tags = props.get("Tags", []) or []
            tag_keys = {t.get("Key") for t in tags if isinstance(t, dict)}
            missing = REQUIRED_TAGS - tag_keys
            if missing:
                errors.append(
                    f"{path}: Resource '{logical_id}' ({res_type}) missing required tags: {sorted(missing)}."
                )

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
            print(f"[PASS] {tpl.relative_to(repo_root)} (syntax + LabRole guardrail + required tags)")

    if all_errors:
        for err in all_errors:
            print(f"[FAIL] {err}", file=sys.stderr)
        return 1

    print(f"Validated {len(templates)} CloudFormation template(s) successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
