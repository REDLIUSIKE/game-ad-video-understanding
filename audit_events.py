"""Reproduce Tables 1–3 and A1 from published records. No image or model access."""
from pathlib import Path
from collections import Counter
from decimal import Decimal
import argparse
import csv
import io

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def evidence(row, prefix):
    # A '0' frame is present. An empty field means no cue was credited.
    return {(False, False): "neither", (True, False): "before_only",
            (False, True): "after_only", (True, True): "both"}[
                bool(row[prefix + "before"]), bool(row[prefix + "after"])]


def audit(check):
    records = read("events.csv")
    assert len(records) == len({(r["clip"], r["id"]) for r in records}) == 14
    ratings = {"Y": "complete", "P": "partial", "M": "omitted", "X": "conflict"}
    result = io.StringIO(newline="")
    w = csv.writer(result, lineterminator="\n")
    w.writerow(["event_id", "reference", "free_evidence", "list_evidence",
                "time_free", "time_list", "object_free", "object_list"])
    for r in records:
        w.writerow([r["clip"] + "-" + r["id"], r["reference"],
                    evidence(r, "free_"), evidence(r, "")] +
                   [ratings[r[p + c]] for c in ("regular", "explicit") for p in ("free_", "")])
    for prefix, expected in [("free_", [10, 2, 2, 0]), ("", [8, 0, 4, 2])]:
        counts = Counter(evidence(r, prefix) for r in records)
        order = ["neither", "before_only", "after_only", "both"]
        assert [counts[k] for k in order] == expected
        print("Table 1", prefix or "list", {k: counts[k] for k in order})
    for prompt, counts in [("regular", [1, 2, 4, 2, 4, 1]), ("explicit", [1, 1, 3, 2, 6, 1])]:
        pairs = Counter(r["free_" + prompt] + r[prompt] for r in records)
        assert pairs == Counter(dict(zip(["XY", "MP", "PM", "PP", "MM", "XX"], counts)))
        print("Table 2", prompt, dict(sorted(pairs.items())))
    dest = ROOT / "event_trace.csv"
    if check:
        assert dest.read_bytes() == result.getvalue().encode("utf-8"), "event_trace.csv differs"
    else:
        dest.write_bytes(result.getvalue().encode("utf-8"))
    costs = read("caption_costs.csv")
    assert len({(r["clip"], r["condition"]) for r in costs}) == len(costs) == 18
    for arm, prompt, tokens, seconds, caps in [
            ("free", "time", 12292, "20.97", 0), ("list", "time", 19135, "43.60", 2),
            ("free", "object", 11994, "19.00", 0), ("list", "object", 18935, "42.15", 2)]:
        first = [r for r in costs if r["condition"] == arm]
        last = [r for r in costs if r["condition"] == arm + "_" + prompt]
        assert len(first) == len(last) == 3
        assert sum(int(r["calls"]) for r in first + last) == 21
        assert sum(int(r["output_tokens"]) for r in first) == (1288 if arm == "free" else 4036)
        assert sum(int(r["at_limit"]) for r in first) == caps
        n = sum(int(r["input_tokens"]) + int(r["output_tokens"]) for r in first + last)
        t = sum(Decimal(r["seconds"]) for r in first + last)
        k = sum(int(r["at_limit"]) for r in last)
        assert (n, f"{t:.2f}", k) == (tokens, seconds, caps)
        print("Table 3", arm, prompt, n, f"{t:.2f}", k)
    print("Table A1: 14 paired events verified" if check else "Wrote event_trace.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Verify the published table without writing files.")
    audit(parser.parse_args().check)
