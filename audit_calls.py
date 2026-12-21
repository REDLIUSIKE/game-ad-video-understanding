"""Recompute API costs in Tables 3 to 6 and check the paired facts in Table 5.

Run with --check to compare the included CSV without writing anything.
Only the Python standard library and archived data are used.
"""
import argparse
import csv
from decimal import Decimal
import io
from pathlib import Path

BASE = Path(__file__).resolve().parent


def read(name):
    with (BASE / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def check(test, message):
    if not test:
        raise ValueError(message)


def aggregate(source, records):
    actual = len(records) if source == "requests" else sum(int(r["calls"]) for r in records)
    if source == "reuse":
        inputs = outputs = ""
        tokens = sum(int(r["tokens"]) for r in records)
    else:
        inputs = sum(int(r["input_tokens"]) for r in records)
        outputs = sum(int(r["output_tokens"]) for r in records)
        tokens = inputs + outputs
    if source == "requests":
        seconds = sum(Decimal(r["duration_ms"]) for r in records) / 1000
        check(tokens == sum(int(r["tokens"]) for r in records), "Request total")
    else:
        seconds = sum(Decimal(r["seconds"]) for r in records)
    return actual, inputs, outputs, tokens, seconds


def audit(verify):
    sources = {name: read(name) for name in ("caption_costs", "requests", "reuse")}
    buf = io.StringIO(newline="")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["task", "scope", "policy", "calls", "input_tokens", "output_tokens",
                "total_tokens", "summed_seconds", "source"])
    def line(source, task, scope, policy, *conditions):
        rows = [r for r in sources[source] if r.get("condition", r.get("arm")) in conditions]
        check(set(conditions) == {r.get("condition", r.get("arm")) for r in rows}, scope)
        calls, inputs, outputs, total, duration = aggregate(source, rows)
        w.writerow([task, scope, policy, calls, inputs, outputs, total, f"{duration:.6f}", source + ".csv"])
        return calls, inputs, outputs, total, duration

    ledger = {}
    for block, suffix in [("observe", ""), ("write_time", "_time"), ("write_object", "_object"),
                          ("through_time", "_time"), ("through_object", "_object")]:
        for arm in ("free", "list"):
            selected = [arm + suffix] if not block.startswith("through") else [arm, arm + suffix]
            ledger[arm, block] = line("caption_costs", "frame_notes", block, arm, *selected)
    delta = [ledger["list", b][i] - ledger["free", b][i] for b in ("observe", "write_time") for i in (1, 2)]
    check(delta == [810, 2748, 2741, 544] and sum(delta) == 6843, "Chronological token difference")
    print("Table 3. Input and output differences for observation and writing", delta, sum(delta))

    for arm, stage in (("separate", "solo"), ("grouped", "group"), ("reversed", "reversed")):
        item = line("requests", "attribute_checks", "verification", arm, stage)
        print("Table 4.", arm, item[0], item[3], item[4])
    full = []
    for arm, stage, report in [("separate", "solo", "description_single"), ("grouped", "group", "description_group")]:
        full.append(line("requests", "attribute_checks", "through_report", arm, "observe", stage, report))
    check([(r[0], r[3], r[4]) for r in full] == [(20, 55345, Decimal("159.466")), (11, 50635, Decimal("164.188"))], "Full paths")
    r = read("reports")
    before, after = [{int(x["item"]) for x in r if x[k] == "hit"} for k in ("separate", "grouped")]
    check(len(r) == 10 and len(before) == 7 and len(after) == 6, "Report facts")
    check(before - after == {9, 10} and after - before == {2}, "Changed facts")
    print("Table 5. Complete facts kept, gained and lost", sorted(before & after), sorted(after - before), sorted(before - after))
    print("All baseline facts preserved", bool(before) and before <= after)

    for arm in ("plain", "reuse"):
        row = line("reuse", "single_image", "paired_decisions", arm, arm)
        print("Table 6.", arm, row[0], row[3], f"{row[4]:.2f}")
    raw = sources["reuse"]
    def choices(arm):
        return {r["unit"]: (r["reply"], r["selected"]) for r in raw if r["arm"] == arm}
    check(len(raw) == 60 and len(choices("plain")) == 30 and choices("plain") == choices("reuse"), "Choice equality")
    check(sum(r["arm"] == "reuse" and r["calls"] == "1" for r in raw) == 9, "One-call pairs")
    target = BASE / "inference_costs.csv"
    content = buf.getvalue().encode("utf8")
    if verify:
        check(target.read_bytes() == content, "inference_costs.csv differs")
    else:
        target.write_bytes(content)
    print("All cost and paired-outcome checks passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    audit(parser.parse_args().check)
