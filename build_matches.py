"""Derive the per-icon table from model-independent distances and scored reference labels."""
from collections import defaultdict
from pathlib import Path
import argparse
import csv
import io
import math

from reproduce import assign, evaluate, read

ROOT = Path(__file__).resolve().parent
RULES = [
    ('position', 'fixed', 'position', 0.10),
    ('fixed_appearance', 'fixed', 'appearance', 0.10),
    ('fixed_joint', 'fixed', 'joint', 0.10),
    ('aligned_appearance', 'aligned', 'appearance', 0.10),
    ('aligned_joint', 'aligned', 'joint', 0.10),
    ('fixed_joint_posthoc', 'fixed', 'joint', 0.14),
]


def derive(split):
    windows = defaultdict(list)
    for row in read('windows'):
        windows[row['frame']].append((int(row['x']), int(row['y'])))
    matrices = defaultdict(dict)
    for row in read('distances'):
        if row['split'] == split:
            for field in ('fixed', 'aligned'):
                key = (row['first'], row['second'])
                matrices[key].setdefault(field, {})[int(row['src'])-1, int(row['dst'])-1] = float(row[field])

    # Compute assignments without object IDs, including the separate post-hoc sensitivity check.
    predictions = {}
    for (a, b), grids in matrices.items():
        predictions[a, b] = {
            name: assign(windows[a], windows[b], grids[field], method, tau)
            for name, field, method, tau in RULES
        }
    truth = {r['frame']: (r['objects'], r['borders']) for r in read('reference')}
    # Independent cross-check against the results in the reproduction script.
    scores = {name: evaluate(split, field, method, tau)[0][0]
              for name, field, method, tau in RULES}
    flags = {'?': 'unclear', '1': 'on', '0': 'off'}
    for (a, b), methods in predictions.items():
        names, states = truth[a]
        targets, borders = truth[b]
        for i, name in enumerate(names):
            j = targets.find(name)
            earlier = flags[states[i]]
            later = flags[borders[j]] if j >= 0 else 'not_applicable'
            if j < 0:
                change = 'no_counterpart'
            elif 'unclear' in (earlier, later):
                change = 'unknown'
            else:
                change = 'stable' if earlier == later else 'changed'
            reference = targets[j] if j >= 0 else 'none'
            out = {'cohort':split, 'first_frame':a, 'second_frame':b,
                   'source':name, 'reference_target':reference,'border_before':earlier,
                   'border_after':later, 'border_change':change}
            for method, q in methods.items():
                out[method] = targets[q[i]] if q[i] >= 0 else 'none'
                if (out[method] == reference) != scores[method][a,b,name]:
                    raise ValueError('Mismatch in assignment scoring')
            status = (out['fixed_joint'] == reference, out['aligned_joint'] == reference)
            out['paired_result'] = {(True,True):'retained', (False,True):'corrected',
                                    (True,False):'lost', (False,False):'both_wrong'}[status]
            yield out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='compare without writing')
    args = parser.parse_args()
    rows = [r for group in ('main', 'extra') for r in derive(group)]
    data = io.StringIO()
    writer = csv.DictWriter(data, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    path = ROOT / 'matches.csv'
    content = data.getvalue().encode('utf-8')
    if args.check:
        if path.read_bytes().replace(b'\r\n', b'\n') != content:
            raise SystemExit('The matches table differs from the computed rows.')
    else:
        path.write_bytes(content)
    print(f'{len(rows)} source-icon decisions across two cohorts.')
    for row in rows:
        if row['paired_result'] != 'retained':
            print(row['cohort'], row['first_frame'], row['second_frame'], row['source'],
                  row['paired_result'], row['border_change'])


if __name__ == '__main__':
    main()
