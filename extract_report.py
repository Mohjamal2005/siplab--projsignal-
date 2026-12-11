import json
import sys


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: python extract_report.py <transcript> <report.json>")
    lines = open(sys.argv[1], encoding="utf-8").read().split("\n")
    verdict_lines = [i for i, line in enumerate(lines) if '"overall_verdict"' in line]
    if not verdict_lines:
        sys.exit("no REPORT JSON found in the transcript")
    v = verdict_lines[-1]
    start = v
    while start > 0 and lines[start].strip() != "{":
        start -= 1
    end = len(lines)
    for i in range(v, len(lines)):
        if "Handoff Report" in lines[i]:
            end = i
            break
    text = " ".join(line.strip() for line in lines[start:end] if line.strip())
    text = text[: text.rindex("}") + 1]
    report = json.loads(text)
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"wrote {sys.argv[2]}: {report['test_id']} -> {report['overall_verdict']} / {report['overall_failure_stage']}")


if __name__ == "__main__":
    main()
