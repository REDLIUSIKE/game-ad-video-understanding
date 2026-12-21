"""Trace equations (1)–(6) in the manuscript from archived records.

Run python trace_workflow.py from the repository. Python 3.9+ only.
The examples are independent comparisons. This script reads saved replies,
ratings, request totals and distances. It makes no model or network calls.
"""
from math import dist
from reproduce import assign, read


def notes():
    # Equation 1. Inspect the text actually passed to the reporting call.
    notes_by_frame = {(r['clip'], r['frame'], r['policy']): r['passed_to_summary']
                      for r in read('examples/observations')}
    excerpts = [
        ('T1', '30', 'vf-30|左侧|床铺上一人躺着'),
        ('T1', '50', 'vf-50|左上角床铺旁|男子坐在床上'),
        ('T3', '0', '笔|右侧|白色笔尖指向空格'),
        ('T3', '10', '手|左上角|握着红色笔帽的笔'),
    ]
    print('(1) Images -> notes -> report')
    for clip, frame, text in excerpts:
        assert text in notes_by_frame[clip, frame, 'list']
        print(f'    {clip} frame {frame}    {text}')
    assert '蜷缩着' in notes_by_frame['T1', '50', 'free']
    events = {r['clip'] + '-' + r['id']: r for r in read('events')}
    both = {k for k, r in events.items() if r['before'] and r['after']}
    assert len(events) == 14 and both == {'T1-3', 'T3-1'}
    assert not any(r['free_before'] and r['free_after'] for r in events.values())
    for key, grade in [('T1-3', 'Y'), ('T3-1', 'P')]:
        r = events[key]
        assert r['regular'] == grade
        print(f"    {key}    {r['before']} -> {r['after']}    "
              f"time-ordered report: {dict(Y='complete', P='partial')[grade]}")


def group():
    # Equation 2. The reference crop counts for cost but has no scored answer.
    rows = list(read('requests'))
    print('(2) Two questions about one crop, T4a')
    totals = []
    for arm, key in [('solo', 'separate'), ('group', 'grouped')]:
        calls = [r for r in rows if r['condition'] == arm]
        frame = {r['attribute']: r for r in calls if r['frame'] == '40'}
        order = ('weapon', 'effect') if arm == 'solo' else ('both',)
        answer = {r['attribute']: r[key] for r in read('attributes') if r['frame'] == '40'}
        pair = (answer['weapon'], answer['effect'])
        tokens = [int(frame[a]['tokens']) for a in order]
        output = sum(int(frame[a]['output_tokens']) for a in order)
        if arm == 'solo':
            assert (pair, tokens, output) == (('N', 'N'), [548, 636], 213)
        else:
            assert (pair, tokens, output) == (('S', 'N'), [1444], 899)
        print(f'    Frame 40    {key} {pair}    {sum(tokens)} tokens ({output} output)')
        totals.append((len(calls), sum(int(r['tokens']) for r in calls),
                       sum(int(r['duration_ms']) for r in calls)))
    old, new = totals
    assert totals == [(18, 12756, 32064), (9, 8625, 23901)]
    print(f'    Nine crops    {old[0]} -> {new[0]} calls, '
          f'{1-new[1]/old[1]:.1%} fewer tokens, '
          f'{1-new[2]/old[2]:.1%} less summed request time')
    print(f'    Add observation and writing    {old[0]+2} -> {new[0]+2} calls')


def reuse():
    # Equation 3. Compare the archived choices. Raw cache keys are private.
    rows = {(r['unit'], r['arm']): r for r in read('reuse')}
    units = {u for u, arm in rows}
    assert len(units) == 30
    assert all(rows[u, 'plain']['selected'] == rows[u, 'reuse']['selected'] for u in units)
    print('(3) Exact request reuse, T1-10-0')
    for arm, calls, tokens in [('plain', 2, 866), ('reuse', 1, 433)]:
        r = rows['T1-10-0', arm]
        assert (int(r['calls']), int(r['tokens']), r['selected']) == (calls, tokens, 'AA')
        print(f"    {arm}    calls={calls}, tokens={tokens}, choice={r['selected']}")
    print('    Same choice on all 30 pairs. Correctness was not scored.')


def retention():
    # Equation 4. A partial mention does not count as a complete fact.
    rows = list(read('reports'))
    before, after = ({int(r['item']) for r in rows if r[arm] == 'hit'}
                     for arm in ('separate', 'grouped'))
    assert before == {1, 3, 4, 5, 8, 9, 10} and after == {1, 2, 3, 4, 5, 8}
    print(f'(4) Full facts    F0={sorted(before)}, F1={sorted(after)}')
    print(f'    Kept {sorted(before & after)}, lost {sorted(before - after)}, '
          f'gained {sorted(after - before)}')
    print(f'    Nonempty baseline and every fact retained? {bool(before) and before <= after}')


def icons():
    # Equation 5 starts at the saved RGB distances, after the pixel calculation.
    rows = [r for r in read('distances') if r['split'] == 'main']
    edge, = (r for r in rows if (r['first'], r['second'], r['src'], r['dst'])
             == ('570', '600', '3', '3'))
    fixed, aligned = float(edge['fixed']), float(edge['aligned'])
    assert (fixed, aligned) == (0.10459, 0.05432)
    print('(5) Frames 570 -> 600, slot 3 -> 3')
    print(f'    Eligible at 0.10    fixed {fixed} {fixed <= .10}, '
          f'aligned {aligned} {aligned <= .10}')
    print(f'    Later sensitivity check at 0.14    fixed {fixed <= .14}')

    # Equation 6. Frame slots are in file order. The solver uses zero-based indices.
    left, right = ([(int(r['x']), int(r['y'])) for r in read('windows') if r['frame'] == f]
                   for f in ('450', '480'))
    costs = {(int(r['src']) - 1, int(r['dst']) - 1): float(r['aligned'])
             for r in rows if (r['first'], r['second']) == ('450', '480')}
    swap = assign(left, right, costs, 'appearance', .10)
    keep = assign(left, right, costs, 'joint', .10)
    assert (swap, keep) == ((1, 0, 2), (0, 1, 2))
    print('(6) Frames 450 -> 480')
    for rule, match in [('appearance', swap), ('joint', keep)]:
        values = [costs[i, j] for i, j in enumerate(match)]
        travel = sum(dist(left[i], right[j]) for i, j in enumerate(match))
        if rule == 'appearance':
            limit = sum(values) + .02 * len(match)
            assert round(limit, 5) == .21132
            print(f'    k={len(match)}, maximum allowed cost={limit:.5f}')
        assert sum(values) <= limit
        print(f'    {rule}    target slots {[j+1 for j in match]}    '
              f'{sum(values):.5f}    {travel:.2f} px')
    # Only now use the identity labels to check the result.
    ids = {r['frame']: r['objects'] for r in read('reference')}
    assert ids['450'] == ''.join(ids['480'][j] for j in keep) == 'DEF'
    print('    The joint choice preserves D, E and F.')


if __name__ == '__main__':
    notes()
    group()
    reuse()
    retention()
    icons()
