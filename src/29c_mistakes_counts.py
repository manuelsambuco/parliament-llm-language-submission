"""Counts of the agent mistakes logged in mistakes.md (table part, above "## Choices") -> results/23_mistakes_counts.md.

Rules (stated here so the counts can be checked):
- a mistake row = a table line starting with "| 20" above the "## Choices" heading;
- approval rows = rows whose "what happened" starts with "Manuel approved": they record a decision, not a mistake,
  and are excluded from the counts;
- rows copied from the run-2 / run-3 logs = session task containing "copied from mistakes1.md" or "mistakes3.md";
- found_by is counted by its first word (the allowed values of mistakes.md); anything else is listed as "other".
Usage: uv run python src/29c_mistakes_counts.py
"""
import collections
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEADER = ("# tool: Claude Code on the web; model: claude-opus-5-5 (advisor session, 5 Dec 2026); "
          "script: src/29c_mistakes_counts.py; input: mistakes.md")
FOUND = ["manuel_by_hand", "manuel_in_R", "fresh_session", "critic_subagent", "check_script", "agent_itself"]
SPLIT = re.compile(r"(?<!\\) \| ")


def main():
    text = (ROOT / "mistakes.md").read_text(encoding="utf-8")
    table = text[: text.index("\n## Choices")]
    rows = []
    for line in table.splitlines():
        if line.startswith("| 20"):
            c = SPLIT.split(line.strip().strip("|").strip())
            assert len(c) == 9, (len(c), line[:80])
            rows.append(c)
    # Conventions decided by Manuel on 5 Dec 2026 (recorded in the "Choices" section of mistakes.md); applied
    # here instead of rewriting rows (append only):
    # (b) findings of the second chat Manuel used for reviews count as manuel_by_hand: the rows of the reviews of
    #     the draft report and of the draft error analysis;
    # row of the advisor's marker-method proposal: found by the marker worker session, so fresh_session.
    for r in rows:
        if r[1].startswith(("Draft write-up report.md (advisor session)", "Draft error-analysis.md (advisor session)")) \
                and r[5].startswith("fresh_session"):
            r[5] = "manuel_by_hand (second chat, convention of 5 Dec 2026)"
        if r[1].startswith("Advisor's proposal for marker method v2") and r[5].startswith("agent_itself"):
            r[5] = "fresh_session (convention of 5 Dec 2026)"
    approvals = [r for r in rows if r[4].startswith("Manuel approved")]
    mist = [r for r in rows if not r[4].startswith("Manuel approved")]
    copied = [r for r in mist if "copied from mistakes1.md" in r[1] or "copied from mistakes3.md" in r[1]]
    advisor = [r for r in mist if "advisor" in r[1].lower()]
    types = collections.Counter(r[3] for r in mist)
    found = collections.Counter((r[5].split()[0] if r[5].split() and r[5].split()[0] in FOUND else "other") for r in mist)
    out = [HEADER, "", "# Agent mistakes logged in mistakes.md", "",
           f"- dated table rows: {len(rows)}; approval rows (excluded): {len(approvals)}; **mistakes: {len(mist)}**",
           f"- of which copied from the run-2 / run-3 logs: {len(copied)}",
           f"- of which made by an advisor session (session task names the advisor): {len(advisor)}", "",
           "## By error type", "", "| error_type | n |", "|---|---|"]
    out += [f"| {k} | {v} |" for k, v in types.most_common()]
    out += ["", "## By who found it", "", "| found_by | n |", "|---|---|"]
    out += [f"| {k} | {v} |" for k, v in found.most_common()]
    out += ["", "## Error type by who found it", ""]
    fcols = [f for f in FOUND if found[f]] + (["other"] if found["other"] else [])
    out += ["| error_type | " + " | ".join(fcols) + " |", "|---|" + "---|" * len(fcols)]
    for t, _ in types.most_common():
        cnt = collections.Counter((r[5].split()[0] if r[5].split() and r[5].split()[0] in FOUND else "other")
                                  for r in mist if r[3] == t)
        out.append(f"| {t} | " + " | ".join(str(cnt[f]) for f in fcols) + " |")
    out += ["", "## Who made it (advisor session vs other sessions) by error type", "",
            "| error_type | advisor session | other sessions |", "|---|---|---|"]
    for t, _ in types.most_common():
        a = sum(1 for r in advisor if r[3] == t)
        out.append(f"| {t} | {a} | {types[t] - a} |")
    out += ["", "## By date of the row (a proxy for the project phase)", "", "| date | n |", "|---|---|"]
    out += [f"| {d} | {c} |" for d, c in sorted(collections.Counter(r[0] for r in mist).items())]
    # Extra counts used in error-analysis.md; each rule is stated next to its number.
    fb = lambda r: r[5].split()[0] if r[5].split() else ""
    jud = [r for r in mist if r[3] in ("claim.overstated", "method.wrong", "choice.unasked")]
    workers = [r for r in mist if "advisor" not in r[1].lower()]
    work_nc = [r for r in workers if r[3] != "code.runs_but_wrong"]
    codex = [r for r in mist if "codex" in r[2].lower() or "gpt-6" in r[2].lower()]
    omis = [r for r in mist if r[4].startswith("Omission")]
    drafts = [r for r in mist if r[1].lower().startswith("draft")]
    adv_fresh_critic = [r for r in advisor if fb(r) == "fresh_session" and "critic" in r[6].lower()]
    adv_prompt = [r for r in workers if "advisor's prompt" in r[4]]
    choices = [l for l in text[text.index("\n## Choices"):].splitlines() if l.startswith("- ")]
    dates = collections.Counter(r[0] for r in mist)
    out += ["", "## Extra counts (rule used in brackets)", "",
            f"- judgement errors (claim.overstated + method.wrong + choice.unasked): {len(jud)}; found by the agent itself: {sum(fb(r) == 'agent_itself' for r in jud)}",
            f"- advisor rows: {len(advisor)}; found by the advisor itself: {sum(fb(r) == 'agent_itself' for r in advisor)}; by Manuel: {sum(fb(r) == 'manuel_by_hand' for r in advisor)}; by fresh sessions: {sum(fb(r) == 'fresh_session' for r in advisor)}, of which by the critic ('critic' in 'how detected'): {len(adv_fresh_critic)}",
            f"- worker rows (session does not name the advisor) other than code errors: {len(work_nc)}; found by the agent itself: {sum(fb(r) == 'agent_itself' for r in work_nc)}",
            f"- worker rows whose 'what happened' says the cause is also in the advisor's prompt (text \"advisor's prompt\"): {len(adv_prompt)}",
            f"- rows by Codex sessions ('Codex' or 'GPT-6' in the model column): {len(codex)}; by other (claude-opus-5-5) sessions: {len(mist) - len(codex)}",
            f"- omissions ('what happened' starts with 'Omission'): {len(omis)}; overstated claims: {types['claim.overstated']}",
            f"- rows from reviews of drafts (session starts with 'Draft'): {len(drafts)}",
            f"- rows dated 18 Nov - 1 Dec: {sum(v for k, v in dates.items() if '2026-11-18' <= k <= '2026-12-01')}",
            f"- rows dated 5 Dec: {dates['2026-12-05']}; of which draft reviews: {sum(1 for r in drafts if r[0] == '2026-12-05')}; critic findings ('critic finding' in session): {sum(1 for r in mist if r[0] == '2026-12-05' and 'critic finding' in r[1])}",
            f"- entries in the section 'Choices the agent made without asking' (lines starting with '- '): {len(choices)}"]
    (ROOT / "results" / "23_mistakes_counts.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[3:]))


if __name__ == "__main__":
    main()
