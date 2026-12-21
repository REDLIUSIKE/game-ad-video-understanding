"""Check media integrity and check the exported observations against the archived records."""
import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
E = ROOT / "examples"


def rows(p):
    with p.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def require(ok, what):
    if not ok:
        raise ValueError(what)


def check():
    manifest = (E / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    for line in manifest:
        digest, name = line.split("  ", 1)
        item = (E / name).resolve()
        require(E.resolve() in item.parents, "File outside examples/")
        require(hashlib.sha256(item.read_bytes()).hexdigest() == digest, name)
    videos = {d["clip"]: d for d in rows(E / "videos/metadata.csv")}
    require(set(videos) == {"T1", "T2", "T3", "T4a", "T4b"}, "Clip IDs")
    require(sum(int(x["frames"]) for x in videos.values()) == 510, "Displayed frames")
    samples = rows(E / "frames/metadata.csv")
    require(len(samples) == len({(x["source"], x["frame"]) for x in samples}) == 49, "Frame IDs")
    require(sum(int(x["observation"]) for x in samples) == 35, "First-pass images")
    for x in samples:
        clip = videos[x["clip"]]
        frame, first, last, fps = [int(n) for n in (x["frame"], clip["first_frame"], clip["last_frame"], clip["fps"])]
        require(first <= frame <= last and int(clip["frames"]) == last - first + 1, "Interval")
        require(int(x["clip_ms"]) == round((frame-first)*1000/fps) and int(x["source_ms"]) == round(frame*1000/fps), "Frame clock")
        require(hashlib.sha256((E / "frames" / x["file_name"]).read_bytes()).hexdigest() == x["sha256"], "Frame bytes")
        require((E / "videos" / clip["file_name"]).is_file(), "Missing video")
        if x["crop"] != "none":
            require((E / "crops" / x["crop"]).is_file(), "Verification crop")
    require({x["frame"] for x in samples if x["crop"] != "none"} == {str(i) for i in range(0,161,20)}, "Crop frames")
    require({x["frame"] for x in samples if x["icon_set"] != "none"} == {x["frame"] for x in rows(ROOT / "reference.csv")}, "Icon labels")
    q = rows(E / "observations.csv")
    s = rows(E / "summaries.csv")
    require(len(q) == len({(x["clip"], x["policy"], x["frame"]) for x in q}) == 36, "Single-frame calls")
    require(len(s) == len({(x["clip"], x["policy"], x["summary_prompt"]) for x in s}) == 12, "Summaries")
    for x in q:
        require((E / x["image"]).is_file(), x["image"])
        require(x["image"] == "frames/{}-{:03d}.jpg".format(x["clip"], int(x["frame"])), "Observation link")
        text = x["answer"].strip()
        if x["policy"] == "list":
            lines = text.splitlines()
            if x["stop"] == "length":
                lines = lines[:-1]
            text = "\n".join(line for line in lines if line.count("|") == 2)
        require(text == x["passed_to_summary"], "Text used for summary")
    for record in rows(ROOT / "caption_costs.csv"):
        records = [x for x in q+s if record["clip"] == x["clip"] and record["condition"] == x["policy"] + ("_"+x["summary_prompt"] if "summary_prompt" in x else "")]
        require(len(records) == int(record["calls"]), "Calls per condition")
        for field in ("input_tokens","output_tokens"):
            require(sum(int(r[field]) for r in records) == int(record[field]), field)
        require(sum(r["stop"] == "length" for r in records) == int(record["at_limit"]), "Length caps")
        require(abs(sum(float(r["request_seconds"]) for r in records)-float(record["seconds"])) < 0.00001, "Timing")
    require(len(rows(ROOT / "events.csv")) == 14 and len(rows(ROOT / "attributes.csv")) == 16 and len(rows(ROOT / "reports.csv")) == 10, "Denominators")
    print("5 silent clips, 49 unique evidence frames, 9 crops, 36 observations and 12 reports checked.")
    print("Verified recorded timings, token counts and file hashes. No inference performed.")


if __name__ == "__main__":
    check()
