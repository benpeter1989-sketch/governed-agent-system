# One-Page Overview

中文版：[OVERVIEW.zh.md](OVERVIEW.zh.md) · Back to [README.md](README.md)

## What this is

A delivery-governance toolchain for work that must be checkable afterwards: substantive work is registered first, submitted with full originals and evidence, blind-reviewed independently, and signed off only after defects are acknowledged and fixed. It makes human review reproducible and traceable, with machine-verifiable audit trails.

## What it can do

- Prove that file bytes match their hash seals and that records were not silently rewritten
- Catch format errors, missing pieces, and attempts to bypass historical debt
- Distinguish violations, missing files, tampering, and insufficient samples through exit codes, for automation and CI
- Record decisions, errata, and documentation drift, governing the tool's own iteration

## What it cannot do

- **`verify PASS` does not mean the content is correct** — forged source evidence is beyond its reach
- The in-package ROOT hash can be forged; a human must keep the ROOT hash outside the package as the trust anchor
- Seals do not survive a tampered generator; verification detects problems after the fact, it does not prevent them
- Needs a full git repository and Linux; shallow clones, no git, or Windows require adaptation

## Who it is for

Teams in controlled internal environments where human review leads and third parties must be able to re-check the trail. It is not a general-purpose SDK for end users, and it does not replace substantive human judgement.

## Version

8.0 is a version number, not a score. It is the slimmed successor of 7.9 after a major reduction, inheriting the registry, judge window, and anchors without resetting them.
