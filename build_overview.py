"""Rebuild the paired outcomes for the six comparisons on the dataset card.

Only reads released, scored records. No video, API key, or inference is needed.
"""
import argparse
import csv
import io
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def compare(outcome, baseline, variant, pairs):
    # Retain both directions of movement, including losses hidden by a net gain.
    pairs = list(pairs)
    n = len(pairs)
    kept = pairs.count((True, True))
    gained = pairs.count((False, True))
    lost = pairs.count((True, False))
    neither = pairs.count((False, False))
    assert kept + gained + lost + neither == n
    return (outcome, baseline, variant, kept + lost, kept + gained, n,
            gained, lost, kept, neither)


def rows():
    events = read("events")
    attr = read("attributes")
    reports = read("reports")
    icons = [r for r in read("matches") if r["cohort"] == "main"]
    assert (len(events), len(attr), len(reports), len(icons)) == (14, 16, 10, 36)
    # The string "0" is a valid first frame. Only the empty cell means missing.
    def endpoints(r, prefix):
        return all(r[prefix + key] != "" for key in ("before", "after"))
    yield compare("Change with both states recorded", "Paragraph description", "Enumeration",
                  ((endpoints(r, "free_"), endpoints(r, "")) for r in events))
    yield compare("Change fully described", "Paragraph description", "Enumeration",
                  ((r["free_regular"] == "Y", r["regular"] == "Y") for r in events))
    yield compare("Attribute agrees with reference", "Separate", "Grouped",
                  ((r["separate"] == r["reference"], r["grouped"] == r["reference"])
                   for r in attr))
    yield compare("Fact complete in final report", "Separate", "Grouped",
                  ((r["separate"] == "hit", r["grouped"] == "hit") for r in reports))
    for key, name in [("fixed_joint", "Fixed, 0.10"),
                      ("fixed_joint_posthoc", "Fixed, 0.14 (post hoc)")]:
        yield compare("Icon assigned correctly", name, "Aligned, 0.10",
                      ((r[key] == r["reference_target"], r["aligned_joint"] == r["reference_target"])
                       for r in icons))


def render():
    result = list(rows())
    assert [r[3:8] for r in result] == [
        (0, 2, 14, 2, 0), (0, 1, 14, 1, 0), (8, 11, 16, 3, 0),
        (7, 6, 10, 1, 2), (34, 36, 36, 2, 0), (36, 36, 36, 0, 0)]
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(("outcome", "baseline", "variant", "baseline_hits",
                     "variant_hits", "n", "gained", "lost", "kept", "neither"))
    writer.writerows(result)
    return out.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the released overview without writing.")
    args = parser.parse_args()
    path = ROOT / "overview.csv"
    content = render()
    if args.check:
        if path.read_text(encoding="utf-8-sig") != content:
            raise SystemExit("overview.csv differs from the released item-level records.")
        print("Verified all six paired comparisons.")
    else:
        path.write_bytes(content.encode("utf-8"))
