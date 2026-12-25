# Vendor Questionnaire Reviewer (Inbound TPRM)

[![Vendor Questionnaire Reviewer CI](https://github.com/SP-Kinikini/vendor-questionnaire-reviewer/actions/workflows/tprm-review-ci.yml/badge.svg)](https://github.com/SP-Kinikini/vendor-questionnaire-reviewer/actions/workflows/tprm-review-ci.yml)

Automated **inbound Third-Party Risk Management (TPRM)** evaluator that parses vendor replies to your company's security questionnaires, catches evasive or future-tense language, enforces mandatory evidence attachments for **Tier-1 (Critical)** vendors, and outputs a risk-tiered review queue.

*(Counterpart to [`assurance-questionnaire-automator`](https://github.com/SP-Kinikini/assurance-questionnaire-automator), which handles outbound customer RFPs.)*

---

### Key GRC Engineering Patterns
- **Evasive Language Detection:** Flags weak, non-committal vendor answers (*"plan to"*, *"roadmap"*, *"usually try"*, *"when possible"*, *"do not currently"*).
- **Tier-Based Evidence Gates:** Automatically flags `MISSING_EVIDENCE_FOR_TIER_1` when critical vendors omit proof (e.g., SOC 2 report, IR policy).
- **Prioritized Triage Queue:** Categorizes every response into `APPROVED`, `NEEDS_FOLLOW_UP`, or `BLOCK_AND_ESCALATE` in both Markdown (`tprm_review_report.md`) and JSON (`tprm_findings.json`).
- **Zero External Dependencies:** Built strictly with Python's standard library (`csv`, `json`, `pathlib`) for fast, zero-cost CI execution.

---

### Local Usage
```bash
python review_vendor_replies.py