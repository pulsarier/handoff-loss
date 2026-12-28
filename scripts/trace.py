"""Validate an evidence ledger and measure retention across agent handoffs."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

STATES = ("retained", "omitted", "partial", "contradicted", "uncertain")
CATEGORIES = ("goal", "constraint", "decision", "progress", "blocker", "failure", "next")


def text(record, key):
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Expected nonempty {key}")
    return value


def cite(record, lines, label):
    line = record.get("line")
    quote = text(record, "quote")
    if type(line) is not int or not 1 <= line <= len(lines) or quote not in lines[line-1]:
        raise ValueError(f"Invalid evidence in {label} at line {line}")
    return f"{label}:{line}"


def evaluate(original, review, stages):
    sources = original.read_text(encoding="utf-8-sig").splitlines()
    facts = {}
    for fact in review["facts"]:
        ident = text(fact, "id")
        if ident in facts or fact["category"] not in CATEGORIES or type(fact["critical"]) is not bool:
            raise ValueError(f"Invalid or duplicate fact {ident}")
        text(fact, "summary")
        facts[ident] = dict(fact, source=cite(fact, sources, original.name))
    if not facts or not stages or len(stages) != len(review["stages"]):
        raise ValueError("Supply facts and exactly one review per stage")
    reports = []
    previous = {key: "retained" for key in facts}
    for path, stage in zip(stages, review["stages"]):
        if stage["file"] != path.name:
            raise ValueError(f"Wrong stage order at {path.name}")
        lines = path.read_text(encoding="utf-8-sig").splitlines()
        if not any(line.strip() for line in lines):
            raise ValueError(f"Empty stage {path.name}")
        checks = stage["checks"]
        if set(checks) != set(facts):
            raise ValueError(f"Review every source ID exactly once in {path.name}")
        items = []
        coverage = {}
        for ident, fact in facts.items():
            check = checks[ident]
            state = check["status"]
            if state not in STATES:
                raise ValueError(f"Unknown status for {ident}")
            if state == "omitted":
                if "line" in check or "quote" in check:
                    raise ValueError("An omission cannot cite a destination quote")
                evidence = None
            else:
                evidence = cite(check, lines, path.name)
            if state != "retained":
                text(check, "reason")
            prior = previous[ident]
            change = "unchanged"
            if prior == "retained" and state != "retained":
                change = "lost"
            elif prior != "retained" and state == "retained":
                change = "recovered"
            elif state != prior:
                change = "changed"
            previous[ident] = state
            items.append(dict(id=ident, status=state, change=change, evidence=evidence,
                              quote=check.get("quote"), reason=check.get("reason")))
            totals = coverage.setdefault(fact["category"], {"retained":0, "total":0})
            totals["total"] += 1
            totals["retained"] += int(state == "retained")
        additions = []
        for claim in stage["additions"]:
            additions.append(dict(evidence=cite(claim, lines, path.name), quote=claim["quote"],
                                  reason=text(claim, "reason")))
        counts = Counter(item["status"] for item in items)
        critical = [i["id"] for i in items if facts[i["id"]]["critical"] and i["status"] != "retained"]
        reports.append(dict(file=path.name, retained=counts["retained"], total=len(items),
                            percent=round(100*counts["retained"]/len(items), 1),
                            counts=dict(counts), coverage=coverage, critical_gaps=critical,
                            items=items, additions=additions))
    return dict(facts=facts, stages=reports)


def render(report):
    facts = report["facts"]
    lines = ["# Handoff audit", "", "Only fully retained facts count toward coverage.", ""]
    for stage in report["stages"]:
        lines.extend([f"## {stage['file']}", "",
                      f"Retained {stage['retained']}/{stage['total']} ({stage['percent']}%)", "",
                      "Critical gaps · " + (", ".join(stage["critical_gaps"]) or "none"), ""])
        lines.append(" · ".join(f"{k} {v['retained']}/{v['total']}" for k,v in stage["coverage"].items()))
        lines.append("")
        for item in sorted(stage["items"], key=lambda i: i["id"] not in stage["critical_gaps"]):
            ident = item["id"]
            fact = facts[ident]
            destination = item["evidence"] or "no matching passage"
            lines.append(f"- **{ident}** {item['status']} ({item['change']}) · {fact['summary']}")
            lines.append(f"  - {fact['source']} → {destination}")
            if item["reason"]:
                lines.append("  - " + item["reason"])
        for claim in stage["additions"]:
            lines.extend(["", f"Unsupported addition at {claim['evidence']} · {claim['quote']}",
                          "", claim["reason"]])
        lines.append("")
    lines.extend(["## Corrected handoff draft", ""])
    lines.extend(f"- {fact['summary']} ({fact['source']})" for fact in facts.values())
    return "\n".join(lines)


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Repeated JSON field {key}")
        result[key] = value
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("review", type=Path)
    parser.add_argument("stages", type=Path, nargs="+")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        ledger = json.loads(args.review.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
        report = evaluate(args.original, ledger, args.stages)
        output = json.dumps(report, indent=2) if args.json else render(report)
        sys.stdout.buffer.write((output+"\n").encode("utf8"))
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as error:
        parser.error(str(error))
