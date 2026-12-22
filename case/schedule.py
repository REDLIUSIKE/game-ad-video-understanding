"""Reconstruct the initial image batches and peak in-flight calls from calls.csv."""
from pathlib import Path
import csv
import sys

HERE = Path(__file__).resolve().parent


def intervals(rows):
    return [(int(r['offset_ms']), int(r['offset_ms']) + int(r['duration_ms'])) for r in rows]


def peak(rows):
    # Count half-open intervals. At a tie, release a slot before acquiring one.
    events = [(t, d) for a, b in intervals(rows) for t, d in ((a, 1), (b, -1))]
    active = high = 0
    for t, delta in sorted(events):
        active += delta
        high = max(high, active)
    assert active == 0
    return high


def reconstruct():
    with (HERE / 'calls.csv').open(encoding='utf-8-sig', newline='') as stream:
        calls = list(csv.DictReader(stream))
    data = [['run', 'batch', 'first_frame', 'last_frame', 'images', 'start_s', 'end_s', 'prior_batch_in_slot']]
    for group in ('B', 'C', 'C2'):
        subset = [c for c in calls if c['group'] == group]
        rows = [c for c in subset if c['stage'] == 'observe']
        rows.sort(key=lambda r: int(r['image_indices'].split()[0]))
        assert len(rows) == 8 and peak(rows) == 3
        times = intervals(rows)
        start = min(a for a, _ in times)
        assert max(b for _, b in times) <= min(a for a, _ in intervals([c for c in subset if c['stage'] in ('edge','write')]))
        samples = list(range(0, 2195, 10))
        print(group, 'initial calls', len(rows), 'peak', peak(rows))
        # Each initial batch is assigned to the earliest free slot. This records
        # the preceding completion in the schedule, not a server worker ID.
        free = [(start, 0)] * 3
        for i, (row, (a, b)) in enumerate(zip(rows, times)):
            frames = list(map(int, row['image_indices'].split()))
            assert frames == samples[29*i:29*(i+1)]
            assert len(frames) == int(row['pictures'])
            when, previous = min(free)
            assert a >= when
            free.remove((when, previous))
            free.append((b, i + 1))
            data.append([group, i + 1, frames[0], frames[-1], len(frames),
                         f'{(a-start)/1000:.3f}', f'{(b-start)/1000:.3f}', previous or ''])
        if group == 'C':
            reviews = [c for c in subset if c['stage'] == 'edge']
            assert len(reviews) == 8 and peak(reviews) == 3
            assert sum(int(c['pictures']) for c in reviews) == 78
            print('C review calls', len(reviews), 'peak', peak(reviews))
    return data


if __name__ == '__main__':
    rows = reconstruct()
    filename = HERE / 'schedule.csv'
    if sys.argv[1:] == ['--write']:
        with filename.open('w', encoding='utf8', newline='') as stream:
            csv.writer(stream, lineterminator='\n').writerows(rows)
    elif not sys.argv[1:]:
        with filename.open(encoding='utf8', newline='') as stream:
            assert list(csv.reader(stream)) == [[str(x) for x in row] for row in rows]
        print('Verified all 24 initial batches.')
    else:
        raise SystemExit('Run without options to check, or use --write to rebuild schedule.csv.')
