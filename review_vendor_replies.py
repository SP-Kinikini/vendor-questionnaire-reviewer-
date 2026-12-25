import csv
import json
from pathlib import Path

EVASIVE_PHRASES = [
    "plan to",
    "next year",
    "roadmap",
    "usually try",
    "when possible",
    "working toward",
    "do not currently",
]


def evaluate_reply(row: dict) -> dict:
    """Scores an inbound vendor questionnaire reply and flags risk/evidence gaps."""
    answer_lower = row["vendor_answer"].strip().lower()
    tier = row["tier"].strip()
    evidence = row["evidence_attached"].strip()
    has_evidence = evidence.lower() not in ("", "none", "n/a", "pending")
    is_tier_1 = "tier-1" in tier.lower()

    flags = []
    score = 100

    # 1. Detect explicit "No" answers
    if answer_lower.startswith("no"):
        flags.append("EXPLICIT_NO_ANSWER")
        score -= 50

    # 2. Detect evasive, vague, or future-tense promises
    matched_phrases = [p for p in EVASIVE_PHRASES if p in answer_lower]
    if matched_phrases:
        flags.append(f"EVASIVE_OR_PLANNED_LANGUAGE ({', '.join(matched_phrases)})")
        score -= 35

    # 3. Enforce evidence attachment for Tier-1 (Critical) vendors
    if is_tier_1 and not has_evidence:
        flags.append("MISSING_EVIDENCE_FOR_TIER_1")
        score -= 25

    score = max(0, score)

    # Determine triage status
    if score < 50 or (is_tier_1 and flags):
        triage = "BLOCK_AND_ESCALATE"
    elif flags:
        triage = "NEEDS_FOLLOW_UP"
    else:
        triage = "APPROVED"

    return {
        **row,
        "has_evidence": has_evidence,
        "confidence_score": score,
        "risk_flags": flags,
        "triage_status": triage,
    }


def generate_markdown_report(results: list[dict]) -> str:
    """Generates a clean Markdown TPRM review queue."""
    blocked = sum(1 for r in results if r["triage_status"] == "BLOCK_AND_ESCALATE")
    follow_up = sum(1 for r in results if r["triage_status"] == "NEEDS_FOLLOW_UP")
    approved = sum(1 for r in results if r["triage_status"] == "APPROVED")

    lines = [
        "# Inbound TPRM Vendor Questionnaire Review Queue",
        f"**Total Replies Evaluated:** `{len(results)}` | **Block & Escalate:** **{blocked}** | **Needs Follow-Up:** **{follow_up}** | **Approved:** **{approved}**",
        "",
        "| Vendor | Tier | Q-ID | Domain | Score | Triage Status | Flags |",
        "| :--- | :--- | :---: | :--- | :---: | :--- | :--- |",
    ]
    for r in results:
        flag_str = "; ".join(r["risk_flags"]) if r["risk_flags"] else "None"
        lines.append(
            f"| {r['vendor_name']} | {r['tier']} | `{r['question_id']}` | {r['domain']} | "
            f"**{r['confidence_score']}** | **{r['triage_status']}** | {flag_str} |"
        )
    return "\n".join(lines) + "\n"


def main():
    csv_path = Path("data/vendor_replies.csv")
    if not csv_path.exists():
        raise FileNotFoundError(f"Could not find {csv_path}")

    with csv_path.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    evaluated = [evaluate_reply(row) for row in rows]

    Path("tprm_findings.json").write_text(json.dumps(evaluated, indent=2), encoding="utf-8")
    md_report = generate_markdown_report(evaluated)
    Path("tprm_review_report.md").write_text(md_report, encoding="utf-8")

    print(md_report)
    print("[+] Wrote tprm_findings.json and tprm_review_report.md")


if __name__ == "__main__":
    main()