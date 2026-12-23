#!/usr/bin/env python3
"""Trip-wire tests for tools/build.py. Run: python tools/test_build.py (exit 0 = pass).

Not exhaustive: a few checks on the validator's core so a refactor cannot silently disable it.
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import yaml
import build


def test_inverse_covers_every_relation_type():
    """Every relation type in the schema needs an inverse, or emit crashes for everyone (build.py INVERSE[...])."""
    enum = build.SCHEMA["$defs"]["relation"]["properties"]["type"]["enum"]
    missing = [t for t in enum if t not in build.INVERSE]
    assert not missing, f"relation types with no INVERSE: {missing}"


def test_node_validator_rejects_node_missing_required_fields():
    """A node with only an id must fail the schema (this is what build.py exists to catch)."""
    errs = list(build.validator("node").iter_errors({"id": "x"}))
    assert errs, "node missing required fields was accepted"


def test_node_validator_accepts_the_real_dataset():
    """Known-good data must validate, so the validator is not rejecting everything."""
    v = build.validator("node")
    for p in sorted((build.DATA / "nodes").glob("*.yaml")):
        for node in yaml.safe_load(p.read_text(encoding="utf-8")) or []:
            errs = list(v.iter_errors(node))
            assert not errs, f"{p.name}: {node.get('id')}: {[e.message for e in errs]}"


def main():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for t in tests:
        try:
            t()
            print(f"ok   {t.__name__}")
        except AssertionError as e:
            failed += 1
            print(f"FAIL {t.__name__}: {e}")
    print(f"\n{len(tests) - failed}/{len(tests)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
