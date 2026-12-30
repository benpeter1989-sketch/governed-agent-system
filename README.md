# Governed Agent System 8.0

**Delivery governance, blind review, and audit trails for work that must be checkable afterwards.**

> **Risk warning:** A `verify PASS` only proves that formats and hash seals are intact. It does **not** prove that the content is correct. The in-package `ROOT` hash can be forged; keep a copy of the ROOT hash outside the package as your trust anchor. See the one-page [OVERVIEW.md](OVERVIEW.md). 中文版：[README.zh.md](README.zh.md) · [OVERVIEW.zh.md](OVERVIEW.zh.md)

This is a delivery-governance system: registration, evidence, blind review, and signing rules for work whose results must remain auditable. Version 8.0 is the slimmed successor of 7.9 after a major reduction; it inherits the registry, judge window, and anchors without resetting them. **8.0 is a version number, not a score.**

The problem it addresses: "recorded, approved, formally passed" is easily treated as actually done. This system requires substantive deliveries to be registered first, submitted with full originals and evidence, blind-reviewed by an independent reviewer, and signed off only after defects are acknowledged and fixed. If you cannot tell, do not sign; silence is not approval.

## When to use it

- **Model experiments and evaluation packages** — keep samples, results, and review evidence so findings can be re-checked and recomputed later.
- **Audit and internal-compliance deliveries** — leave an audit trail and signing record that cannot be quietly erased.
- **Long-running comparisons and A/B tests** — accumulate precedents, and keep historical verdicts when tools are upgraded.
- **Producer/reviewer separation** — stop the side that produced a result from signing its own pass.
- **Formal packaged deliveries** — machine-check evidence format, hash binding, and registry completeness; humans judge the content itself.
- **Risk-sensitive technical decisions and defect precedents** — register known debt, deadlines, and exemption rules.

Conversely, rapid prototypes, everyday development, and small experiments that need no after-the-fact audit generally do not need it.

## What it provides

- **Registration before delivery** — work enters the system before it counts as run; unregistered or unreferenced work does not count.
- **Hash sealing and anchors** — layered manifests separate runtime code, audit documents, and append-only ledgers, aggregated under a top-level ROOT hash.
- **Blind review** — an independent reviewer checks the full originals, not summaries; missing pieces are refused, not judged.
- **Signing rules** — only the owner, a downstream user, or objective fact can sign a PASS; external review checks logic only.
- **Exit-code contracts** — distinct codes for violations, missing files, tampering, and insufficient samples, so scripts and CI can react precisely.
- **Meta-governance** — decision records, errata, documentation-drift and orphan-file checks govern the tool's own iteration.

## Repository layout

- `governed-8.0/` — rules, decision records, registries, and tooling code
- `governed-8.0/make.py` — sealing and verification entry point
- `governed-8.0/registry-check.py` — registry checks
- `governed-8.0/self-test.py` — self-tests
- `governed-8.0/DECISIONS.md` — decision history (personal data removed, roles generalized)

## Getting started

Requires Python 3. From inside `governed-8.0/`:

```bash
python3 bootstrap.py   # first run: rebuild hash seals, copy the printed ROOT hash outside the package
python3 self-test.py
python3 registry-check.py
python3 make.py --help
```

For the actual subcommands, see each tool's `--help` and `toolkit/VERIFY.md`.

## Known limitations

- Experimental, not a mature framework; real delivery samples are still few and effectiveness is unproven.
- Historical hashes, commits, and personal work records were generalized or removed for publication, so the original seal anchors cannot be recomputed from this package. On first use, create your own registry and anchors.
- Signature checks only verify text format; they cannot stop self-review. Independent review still depends on process and people.
- Some mechanisms are recorded but not yet implemented in code; see `DECISIONS.md` and `TODO.md`.
- Requires a full git repository and a Linux environment; shallow clones, missing git history, or Windows will need adaptation.
- Verification is after the fact: it detects bad commits, it does not prevent them. A tampered generator (`make.py`) defeats the seals.

## License

MIT — see [LICENSE](LICENSE).
