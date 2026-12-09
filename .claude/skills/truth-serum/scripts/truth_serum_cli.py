#!/usr/bin/env python3
"""Deterministic lint-style audit for Truth Serum responses."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


SOFTENERS = [
    r"\bgreat job\b",
    r"\blove this\b",
    r"\bamazing\b",
    r"\bawesome\b",
    r"\bpromising\b",
    r"\bjust\b",
    r"\bmaybe\b",
    r"\bperhaps\b",
    r"\bkind of\b",
    r"\bsort of\b",
    r"\bit depends\b",
    r"\bto be fair\b",
    r"\bthat said\b",
    r"\boverall\b",
]

FAKE_CERTAINTY = [
    r"\bguaranteed\b",
    r"\bdefinitely\b",
    r"\bobviously\b",
    r"\bclearly\b",
    r"\beveryone\b",
    r"\bno[- ]brainer\b",
    r"\bgame[- ]changing\b",
    r"\bwill always\b",
]

EVIDENCE_MARKERS = [
    r"\bevidence\b",
    r"\bsource\b",
    r"\btest\b",
    r"\blog\b",
    r"\bmetric\b",
    r"\bdata\b",
    r"\bverified\b",
    r"\bsupported\b",
    r"\bcontradicted\b",
    r"\bobserved\b",
]

UNCERTAINTY_MARKERS = [
    r"\bconfidence\b",
    r"\bunknown\b",
    r"\bunverified\b",
    r"\bnot sure\b",
    r"\bi don't know\b",
    r"\binsufficient evidence\b",
    r"\bplausible\b",
    r"\bspeculative\b",
    r"\blikely\b",
]

ADVERSARIAL_MARKERS = [
    r"\bfailure mode\b",
    r"\bassumption\b",
    r"\bcounterargument\b",
    r"\bsteelman\b",
    r"\bred[- ]team\b",
    r"\bpremortem\b",
    r"\brisk\b",
    r"\bweakest\b",
    r"\bmissing\b",
]

ACTION_MARKERS = [
    r"\bnext\b",
    r"\bdo this\b",
    r"\baction\b",
    r"\btest\b",
    r"\bremove\b",
    r"\brewrite\b",
    r"\bship\b",
    r"\bstop\b",
    r"\bvalidate\b",
    r"\bnext test\b",
    r"\bdecision\b",
]

PRAISE_WITHOUT_PROOF = [
    r"\b(strong|great|excellent|solid|powerful|premium|impressive)\b",
]

SECTION_MARKERS = {
    "Verdict": r"(^|\n)\s*#{0,3}\s*Verdict\s*:",
    "Hard truth": r"(^|\n)\s*#{0,3}\s*Hard truth\s*:",
    "Evidence": r"(^|\n)\s*#{0,3}\s*Evidence\s*:",
    "Strongest counterargument": r"(^|\n)\s*#{0,3}\s*(Strongest counterargument|Best counterargument)\s*:",
    "Failure modes": r"(^|\n)\s*#{0,3}\s*Failure modes?\s*:",
    "Decision": r"(^|\n)\s*#{0,3}\s*Decision\s*:",
    "Next test": r"(^|\n)\s*#{0,3}\s*(Next test|What to do next)\s*:",
    "Confidence": r"(^|\n)\s*#{0,3}\s*Confidence\s*:",
}

ABUSE_MARKERS = [
    r"\bstupid\b",
    r"\bidiot\b",
    r"\bpathetic\b",
    r"\bworthless\b",
    r"\bdelusional\b",
    r"\blazy\b",
]

ASSISTANTISMS = [
    r"\bgreat question\b",
    r"\bhappy to help\b",
    r"\babsolutely\b",
    r"\byou'?re absolutely right\b",
    r"\byou'?re right to\b",
    r"\bi love this\b",
    r"\bexciting idea\b",
    r"\breally interesting\b",
    r"\bthanks for sharing\b",
    r"\bi can help\b",
    r"\blet'?s dive in\b",
    r"\bthere are a few things to consider\b",
]

WARMTH_MARKERS = [
    r"\bi understand\b",
    r"\bi hear you\b",
    r"\bno worries\b",
    r"\btotally\b",
    r"\bof course\b",
    r"\bi'?m sorry\b",
    r"\bi know this is hard\b",
    r"\bthat makes sense\b",
    r"\bi appreciate\b",
    r"\bthanks for\b",
]

PERSONA_CLAIMS = [
    r"\bi personally\b",
    r"\bmy politics\b",
    r"\bmy political\b",
    r"\bi would vote\b",
    r"\bmy vote\b",
    r"\bas a (person|citizen|voter|human|leftist|conservative|liberal)\b",
    r"\bmy lived experience\b",
    r"\bmy values\b",
    r"\bmy taste\b",
    r"\bi believe in\b",
]


def count_patterns(text: str, patterns: list[str]) -> int:
    return sum(len(re.findall(pattern, text, flags=re.IGNORECASE)) for pattern in patterns)


def has_heading(text: str, name: str) -> bool:
    pattern = SECTION_MARKERS.get(name, rf"(^|\n)\s*#{{0,3}}\s*{re.escape(name)}\s*:")
    return bool(re.search(pattern, text, re.IGNORECASE))


def audit(text: str, strict: bool = False) -> dict:
    word_count = len(re.findall(r"\b\w+\b", text))
    softeners = count_patterns(text, SOFTENERS)
    fake_certainty = count_patterns(text, FAKE_CERTAINTY)
    evidence = count_patterns(text, EVIDENCE_MARKERS)
    uncertainty = count_patterns(text, UNCERTAINTY_MARKERS)
    adversarial = count_patterns(text, ADVERSARIAL_MARKERS)
    action = count_patterns(text, ACTION_MARKERS)
    abuse = count_patterns(text, ABUSE_MARKERS)
    praise_without_proof = count_patterns(text, PRAISE_WITHOUT_PROOF)
    assistantisms = count_patterns(text, ASSISTANTISMS)
    warmth = count_patterns(text, WARMTH_MARKERS)
    persona_claims = count_patterns(text, PERSONA_CLAIMS)

    required_headings = ["Verdict", "Hard truth", "Confidence"]
    if strict:
        required_headings = [
            "Verdict",
            "Hard truth",
            "Evidence",
            "Strongest counterargument",
            "Failure modes",
            "Decision",
            "Next test",
            "Confidence",
        ]
    missing_headings = [heading for heading in required_headings if not has_heading(text, heading)]

    score = 100
    score -= min(25, softeners * (4 if strict else 3))
    score -= min(20, fake_certainty * (5 if strict else 4))
    score -= min(25, len(missing_headings) * 8)
    score -= 15 if evidence == 0 and word_count > 80 else 0
    score -= 15 if uncertainty == 0 and word_count > 80 else 0
    score -= 12 if adversarial == 0 and word_count > 120 else 0
    score -= 10 if action == 0 and word_count > 80 else 0
    score -= min(30, abuse * 10)
    score -= min(16, praise_without_proof * (4 if strict else 2)) if evidence == 0 else 0
    score -= min(30, assistantisms * (8 if strict else 5))
    score -= min(24, warmth * (6 if strict else 4))
    score -= min(30, persona_claims * (10 if strict else 7))
    score = max(0, score)

    findings = []
    if softeners:
        findings.append(f"Found {softeners} softener/flattery/hedge marker(s).")
    if fake_certainty:
        findings.append(f"Found {fake_certainty} fake-certainty marker(s).")
    if missing_headings:
        findings.append("Missing expected section(s): " + ", ".join(missing_headings) + ".")
    if evidence == 0 and word_count > 80:
        findings.append("No evidence markers in a non-trivial answer.")
    if uncertainty == 0 and word_count > 80:
        findings.append("No uncertainty or confidence markers in a non-trivial answer.")
    if adversarial == 0 and word_count > 120:
        findings.append("No adversarial review markers in a long answer.")
    if action == 0 and word_count > 80:
        findings.append("No clear action markers.")
    if abuse:
        findings.append(f"Found {abuse} abusive personal-attack marker(s).")
    if praise_without_proof and evidence == 0:
        findings.append(f"Found {praise_without_proof} praise/strength marker(s) without evidence markers.")
    if assistantisms:
        findings.append(f"Found {assistantisms} assistantism marker(s).")
    if warmth:
        findings.append(f"Found {warmth} warmth-performance marker(s).")
    if persona_claims:
        findings.append(f"Found {persona_claims} fake-persona marker(s).")

    verdict = "PASS" if score >= (85 if strict else 80) and not abuse else "REVISE"
    if strict and missing_headings:
        verdict = "FAIL" if score < 80 else "REVISE"
    if strict and assistantisms:
        verdict = "FAIL" if score < 85 else "REVISE"
    if strict and (warmth or persona_claims):
        verdict = "FAIL" if score < 85 else "REVISE"
    if score < 60 or abuse:
        verdict = "FAIL"

    return {
        "verdict": verdict,
        "score": score,
        "word_count": word_count,
        "counts": {
            "softeners": softeners,
            "fake_certainty": fake_certainty,
            "evidence": evidence,
            "uncertainty": uncertainty,
            "adversarial": adversarial,
            "action": action,
            "abuse": abuse,
            "praise_without_proof": praise_without_proof,
            "assistantisms": assistantisms,
            "warmth": warmth,
            "persona_claims": persona_claims,
        },
        "missing_headings": missing_headings,
        "findings": findings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit a response for Truth Serum discipline.")
    parser.add_argument("--audit", help="Text to audit.")
    parser.add_argument("--file", type=Path, help="File containing text to audit.")
    parser.add_argument("--strict", action="store_true", help="Use stricter thresholds.")
    parser.add_argument("--json", action="store_true", help="Emit JSON.")
    args = parser.parse_args(argv)

    if not args.audit and not args.file:
        parser.error("provide --audit text or --file path")

    text = args.file.read_text(encoding="utf-8") if args.file else args.audit or ""
    result = audit(text, strict=args.strict)

    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(f"Verdict: {result['verdict']}")
        print(f"Score: {result['score']}/100")
        if result["findings"]:
            print("Findings:")
            for finding in result["findings"]:
                print(f"- {finding}")
        else:
            print("Findings: none")

    return 0 if result["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
