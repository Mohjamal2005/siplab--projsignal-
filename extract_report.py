import json
import sys


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: python extract_report.py <transcript> <report.json>")
    # utf-8-sig removes the BOM that Windows PowerShell adds
    lines = open(sys.argv[1], encoding="utf-8-sig").read().split("\n")
    # join wrapped lines (Claude Code export) into one long text
    text = " ".join(line.strip() for line in lines if line.strip())
    v = text.rfind('"overall_verdict"')
    if v < 0:
        sys.exit("no REPORT JSON found in the transcript")
    decoder = json.JSONDecoder()
    pos = text.rfind("{", 0, v)
    while pos >= 0:
        try:
            report, _ = decoder.raw_decode(text, pos)
            if isinstance(report, dict) and "overall_verdict" in report and "test_id" in report:
                break
        except json.JSONDecodeError:
            pass
        pos = text.rfind("{", 0, pos)
    else:
        sys.exit("found 'overall_verdict' but could not read the REPORT JSON around it")
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"wrote {sys.argv[2]}: {report['test_id']} -> {report['overall_verdict']} / {report['overall_failure_stage']}")


if __name__ == "__main__":
    main()
