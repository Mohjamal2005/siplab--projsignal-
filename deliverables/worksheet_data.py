"""Collect the saved test results into the tables of worksheet Parts B-E.

Usage (from the repo root):  python worksheet_data.py > worksheet-data.md
Reads deliverables/tests/<id>/report-{claude,copilot}.json and validator-*.txt
and deliverables/corpus/<id>.truth.yaml. Writes Markdown to stdout.
"""
import json
import os
import re
import sys

import yaml

TESTS = "deliverables/tests"
CORPUS = "deliverables/corpus"
ENVS = [("copilot", "Copilot"), ("claude", "Claude Code")]
KEYS = ["skill", "test_id", "summary", "verdict", "failure_stage", "confidence",
        "evidence", "rfc_ref", "next_check", "rationale"]
GROUP_SKILLS = ["02-call-flow", "04-messaging", "08-isup-cause-mapping"]


def load_json(path):
    try:
        return json.load(open(path, encoding="utf-8-sig"))
    except Exception:
        return None


def load_text(path):
    try:
        return open(path, encoding="utf-8-sig").read()
    except Exception:
        return ""


def frames(finding):
    return sorted({e.get("frame") for e in finding.get("evidence", []) if isinstance(e, dict) and "frame" in e})


cases = sorted(d for d in os.listdir(TESTS) if os.path.isdir(os.path.join(TESTS, d)))
rows = []
for t in cases:
    truth = yaml.safe_load(open(os.path.join(CORPUS, t + ".truth.yaml"), encoding="utf-8"))
    r = {"id": t, "truth": truth, "env": {}}
    for env, _ in ENVS:
        rep = load_json(os.path.join(TESTS, t, f"report-{env}.json"))
        val = load_text(os.path.join(TESTS, t, f"validator-{env}.txt"))
        r["env"][env] = {"report": rep, "val": val,
                         "result": "PASS" if "RESULT PASS" in val else ("FAIL" if "RESULT FAIL" in val else "missing"),
                         "errors": [l for l in val.splitlines() if l.startswith("ERROR")]}
    rows.append(r)

out = []
p = out.append

# ---------------- Part E ----------------
p("## Part E — Corpus evaluation\n")
p("| Test ID | Ground truth (verdict / stage) | AI verdict / stage (Copilot) | AI verdict / stage (Claude Code) | Skills planned | Validator OK (Copilot) | Validator OK (Claude Code) | Correct? | Notes |")
p("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
m = {env: {"n": 0, "cov": 0, "verdict": 0, "stage": 0, "valid": 0, "plan": 0} for env, _ in ENVS}
for r in rows:
    tv, ts = r["truth"]["verdict"], r["truth"]["failure_stage"]
    cells, notes, correct_all = [], [], True
    plan_txt = ""
    for env, label in ENVS:
        e = r["env"][env]; rep = e["report"]; mm = m[env]; mm["n"] += 1
        if not rep:
            cells.append("— (no report)"); correct_all = False; notes.append(f"{label}: no report"); continue
        v, s = rep.get("overall_verdict"), rep.get("overall_failure_stage")
        cells.append(f"{v} / {s}")
        ok_v, ok_s = v == tv, s == ts
        mm["verdict"] += ok_v; mm["stage"] += ok_s
        mm["cov"] += rep.get("coverage") == "complete"
        mm["valid"] += e["result"] == "PASS"
        plan = rep.get("plan", [])
        mm["plan"] += sorted(plan) == sorted(r["truth"].get("expected_skills", []))
        plan_txt = plan_txt or ", ".join(plan)
        correct_all &= ok_v and ok_s
        if e["errors"]:
            notes.append(f"{label}: {len(e['errors'])} validator error(s), e.g. `{e['errors'][0][7:90].strip()}`")
    tick = lambda env: "☑" if r["env"][env]["result"] == "PASS" else "☐"
    p(f"| `{r['id']}` | {tv} / {ts} | {cells[0]} | {cells[1]} | {plan_txt} | {tick('copilot')} | {tick('claude')} | {'☑' if correct_all else '☐'} | {'; '.join(notes)} |")
p("")
for env, label in ENVS:
    mm = m[env]; n = mm["n"]
    p(f"- **{label}:** input coverage {mm['cov']} / {n}, verdict accuracy {mm['verdict']} / {n}, stage accuracy {mm['stage']} / {n}, evidence validity {mm['valid']} / {n}, appropriate skill selection {mm['plan']} / {n}")
p("")

# ---------------- Per-skill checks (Parts B, C) ----------------
for skill in GROUP_SKILLS:
    p(f"## Skill {skill}\n")
    p("| Test ID | Env | verdict / stage | U1 keys | U2 enum | U3 conf | U4 citation errors in this skill | P1 note | evidence frames |")
    p("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    per_case = {}
    for r in rows:
        for env, label in ENVS:
            rep = r["env"][env]["report"]
            if not rep:
                continue
            for i, f in enumerate(rep.get("findings", [])):
                if f.get("skill") != skill:
                    continue
                u1 = all(k in f for k in KEYS)
                v, s = f.get("verdict"), f.get("failure_stage")
                u2 = v in ("pass", "fail", "insufficient_evidence") and ((s == "none") == (v == "pass"))
                c = f.get("confidence")
                u3 = isinstance(c, (int, float)) and 0 <= c <= 1
                errs = [l for l in r["env"][env]["errors"] if f"({skill})" in l]
                p1 = "ignored" in (f.get("rationale") or "")
                fr = frames(f)
                per_case.setdefault(r["id"], {})[env] = (v, s, fr)
                p(f"| `{r['id']}` | {label} | {v} / {s} | {'ok' if u1 else 'MISSING'} | {'ok' if u2 else 'BAD'} | {'ok' if u3 else 'BAD'} | {len(errs)} | {'yes' if p1 else ''} | {fr} |")
    p("")
    p("Cross-environment (Part C): ")
    diffs = []
    for t, d in per_case.items():
        if "copilot" in d and "claude" in d:
            a, b = d["copilot"], d["claude"]
            if a[:2] != b[:2]:
                diffs.append(f"`{t}`: DIFFERENT verdict/stage (Copilot {a[0]}/{a[1]}, Claude {b[0]}/{b[1]})")
            elif a[2] != b[2]:
                diffs.append(f"`{t}`: same verdict/stage; frames Copilot {a[2]} vs Claude {b[2]}")
        else:
            diffs.append(f"`{t}`: finding missing in one environment")
    p("\n".join("- " + x for x in diffs) if diffs else "- identical verdict, stage and cited frames on every case")
    p("")

# ---------------- Part D ----------------
p("## Part D — orchestrator (validator lines)\n")
for env, label in ENVS:
    rule_ok = sum("OK     rule:" in r["env"][env]["val"] for r in rows)
    cit_ok = sum("OK     citations:" in r["env"][env]["val"] for r in rows)
    facts = sum(bool(r["env"][env]["report"] and r["env"][env]["report"].get("facts") is not None and r["env"][env]["report"].get("interpretation")) for r in rows)
    p(f"- **{label}:** rule check OK {rule_ok} / {len(rows)} (G3); citations OK {cit_ok} / {len(rows)} (G4); facts + interpretation present {facts} / {len(rows)} (G5)")

sys.stdout.reconfigure(encoding="utf-8")
print("\n".join(out))
