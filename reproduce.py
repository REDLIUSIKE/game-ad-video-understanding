"""Offline reanalysis of the released tables. Python 3.9+, standard library only."""
import csv
import itertools
import json
import math
from collections import defaultdict, Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent


def read(name):
    with (BASE / (name + '.csv')).open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)


def assign(left, right, costs, rule, threshold):
    """Enumerate partial injective maps in slot order. No IDs or border labels."""
    options = []
    for q in itertools.product(range(-1, len(right)), repeat=len(left)):
        edges = [(i, j) for i, j in enumerate(q) if j >= 0]
        if len(edges) != len(set(j for i, j in edges)):
            continue
        if rule != 'position' and any(costs[i, j] > threshold for i, j in edges):
            continue
        screen = sum(math.dist(left[i], right[j]) for i, j in edges)
        appearance = sum(costs[i, j] for i, j in edges)
        options.append((len(edges), appearance, screen, q))
    k = max(v[0] for v in options)
    candidates = [v for v in options if v[0] == k]
    best = min(v[1] for v in candidates)
    if rule == 'appearance':
        return min(candidates, key=lambda v: v[1])[3]
    if rule == 'joint':
        candidates = [v for v in candidates if v[1] <= best + 0.02 * k + 1e-10]
    return min(candidates, key=lambda v: v[2])[3]


def evaluate(split, field, rule, threshold=0.10):
    windows = defaultdict(list)
    for r in read('windows'):
        windows[r['frame']].append((int(r['x']), int(r['y'])))
    costs = defaultdict(dict)
    for r in read('distances'):
        if r['split'] == split:
            costs[r['first'], r['second']][int(r['src'])-1, int(r['dst'])-1] = float(r[field])
    predictions = {(a, b): assign(windows[a], windows[b], matrix, rule, threshold)
                   for (a, b), matrix in costs.items()}
    ref = {r['frame']: (r['objects'], r['borders']) for r in read('reference')}
    total, seen, changed, full, errors = {}, {}, {}, {}, {}
    for (a, b), q in predictions.items():
        ids, states = ref[a]
        targets, flags = ref[b]
        expected = tuple(targets.find(label) for label in ids)
        entering = {label for j, label in enumerate(targets) if j not in q}
        full[a, b] = q == expected and entering == set(targets) - set(ids)
        for i, j in enumerate(q):
            key = (a, b, ids[i])
            target = expected[i]
            ok = j == target
            total[key] = ok
            if not ok:
                errors[key] = targets[j] if j >= 0 else '-'
            if target >= 0 and '?' not in (states[i], flags[target]):
                seen[key] = ok
                if states[i] != flags[target]:
                    changed[key] = ok
    return (total, seen, changed, full), errors


def localizer_scores(data):
    """Rescore archived predictions. The reference radius is the center tolerance."""
    windows = defaultdict(list)
    for r in read('windows'):
        windows[r['frame']].append(tuple(int(r[k]) for k in ('x','y','radius')))
    truth = {r['frame']: (r['objects'], r['borders']) for r in read('reference')}
    empty, centers, borders, links, joint = {}, {}, {}, {}, {}
    for t, found in data['frames'].items():
        if int(t) <= 140:
            empty[t] = len(found) == 0
            continue
        assert len(found) == len(windows[t])
        for i, (x, y, r, mark) in enumerate(found):
            u, v, radius = windows[t][i]
            centers[t, i] = math.dist((x, y), (u, v)) <= radius
            border = truth[t][1][i]
            if border != '?':
                borders[t, i] = str(mark) == border
    for pair, answers in data['assignments'].items():
        a,b = pair.split('-')
        for i, answer in enumerate(answers):
            label = truth[a][0][i]
            expected = truth[b][0].find(label)
            links[pair,label] = answer == expected
            if (a,i) in borders and (b,expected) in borders:
                joint[pair,label] = links[pair,label] and borders[a,i] and borders[b,expected]
    return (empty, centers, borders, links, joint)


def main():
    events = list(read('events'))
    free = Counter((bool(r['free_before']), bool(r['free_after'])) for r in events)
    fcounts = [free[p] for p in [(0, 0), (1, 0), (0, 1), (1, 1)]]
    print('Paragraph descriptions: neither, pre only, post only, both:', fcounts)
    assert fcounts == [10, 2, 2, 0]
    assert all(r[f] != 'Y' for r in events for f in ('free_regular', 'free_explicit'))
    gains = []
    lost = []
    for r in events:
        for end in ('before', 'after'):
            item = (r['clip'], r['id'], end)
            if r[end] and not r['free_'+end]:
                gains.append(item)
            if r['free_'+end] and not r[end]:
                lost.append(item)
    print('Added endpoints:', gains, 'Lost endpoints:', lost)
    for clip in ['T1', 'T2', 'T3', 'all']:
        group = [r for r in events if clip == 'all' or r['clip'] == clip]
        c = Counter((bool(r['before']), bool(r['after'])) for r in group)
        hits = [sum(r[f] == 'Y' for r in group) for f in ('regular', 'explicit')]
        print(clip, 'neither, pre only, post only, both; two reports:',
              [c[p] for p in [(0, 0), (1, 0), (0, 1), (1, 1)]], hits)
    assert len(events) == 14 and [c[p] for p in [(0,0),(1,0),(0,1),(1,1)]] == [8,0,4,2]
    assert hits == [1, 1]
    valid = list(read('validation'))
    counts = [sum(int(r[k]) for r in valid) for k in ('input','retained','sentence_added','clause_added')]
    print('Validator input, retained, sentence additions, clause additions:', counts)
    assert counts == [87, 68, 1, 4]
    checks = list(read('checks'))
    counts = [sum(int(r[k]) for r in checks) for k in ('decision', 'decision_altered', 'open_matches_review')]
    print('Original endorsed, altered endorsed, open matches:', counts)
    assert counts == [4, 2, 4]
    for split in ('main', 'extra'):
        print('\n', split, '  links | both borders known | changed | full pairs')
        for field, rule in [('fixed','position'), ('fixed','appearance'), ('fixed','joint'),
                            ('aligned','appearance'), ('aligned','joint')]:
            scores, errors = evaluate(split, field, rule)
            print(field, rule, ' '.join(f'{sum(v.values())}/{len(v)}' for v in scores))
            if errors:
                print('   errors (first, second, source) -> prediction:', errors)
            if split == 'main':
                reference = {('fixed','position'): (28,23,8,11),
                             ('fixed','appearance'): (34,26,12,12),
                             ('fixed','joint'): (34,26,12,12),
                             ('aligned','appearance'): (32,24,10,12),
                             ('aligned','joint'): (36,28,12,14)}
                assert tuple(sum(v.values()) for v in scores) == reference[field, rule]
        baseline = evaluate(split, 'fixed', 'joint')[0][0]
        current = evaluate(split, 'aligned', 'joint')[0][0]
        print('Gain:', [x for x in baseline if not baseline[x] and current[x]])
        print('Loss:', [x for x in baseline if baseline[x] and not current[x]])
        # 0.14 is a post-hoc challenge after inspecting the failed fixed windows.
        for t in (0.08, 0.10, 0.12, 0.14):
            for field in ('fixed', 'aligned'):
                scores = evaluate(split, field, 'joint', t)[0][0]
                print(f'{field} joint at {t:.2f}: {sum(scores.values())}/{len(scores)}')
    print('\nSingle-row detector: rescored predictions')
    loc = json.loads((BASE/'localization.json').read_text(encoding='utf8'))
    old, new = (localizer_scores(loc[v]) for v in ('original', 'revised'))
    for name, f, g in zip(('No panel', 'Centers', 'Scorable borders', 'Links', 'Links and both states'), old, new):
        assert f.keys() == g.keys()
        print(name, sum(f.values()), '->', sum(g.values()), '/', len(f))
        print('  repaired', [k for k in f if g[k] and not f[k]], 'lost', [k for k in f if f[k] and not g[k]])
    assert [sum(x.values()) for x in old] == [15,21,19,22,13]
    assert [sum(x.values()) for x in new] == [15,21,19,24,15]


if __name__ == '__main__':
    main()
    from paired_costs import verify
    verify()
