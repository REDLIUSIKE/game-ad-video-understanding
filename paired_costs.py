"""Recalculate paired outcomes and token and timing summaries. No inference."""
import csv
from pathlib import Path

def rows(table):
    with Path(__file__).with_name(table + '.csv').open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def compare(answers, hit):
    original = [hit(r,'separate') for r in answers]
    grouped = [hit(r,'grouped') for r in answers]
    assert len(answers) == len(original) == len(grouped)
    pairs = list(zip(original,grouped))
    return [sum(original),sum(grouped),pairs.count((False, True)),pairs.count((True, False))]


def verify():
    print('\nPaired analysis: separate, grouped, corrected, lost')
    a = rows('attributes')
    f = lambda r, k: r[k] == r['reference']
    for sample,name in [(a,'all'),([r for r in a if r['uncertain_label']=='0'],'less ambiguous')]:
        for kind in ('all','weapon','effect'):
            s = [r for r in sample if kind=='all' or r['attribute']==kind]
            print(name,kind,'n =',len(s),compare(s,f),'reversed',sum(f(r,'reversed') for r in s))
    assert compare(a,f)==[8,11,3,0]
    assert {r['frame'] for r in a if f(r,'grouped') and not f(r,'separate')}=={'40','120','160'}
    reports=rows('reports')
    paired=compare(reports,lambda r,k:r[k]=='hit')
    print('Full report',paired)
    assert paired==[7,6,1,2]
    calls=rows('requests')
    def cost(*conditions):
        r=[v for v in calls if v['condition'] in conditions]
        assert all(int(v['input_tokens'])+int(v['output_tokens'])==int(v['tokens']) for v in r)
        total=(len(r),sum(int(v['tokens']) for v in r),sum(int(v['duration_ms']) for v in r))
        print('+'.join(conditions),'calls/tokens/summed ms',*total)
        return total
    s,g=cost('solo'),cost('group')
    assert s==(18,12756,32064) and g==(9,8625,23901)
    assert cost('reversed')==(9,7770,27747)
    before=cost('observe','solo','description_single')
    after=cost('observe','group','description_group')
    assert before==(20,55345,159466) and after==(11,50635,164188)
    for scope,l,r in [('check',s,g),('through description',before,after)]:
        print(scope,'change in tokens and summed request time',*[f'{r[i]/l[i]-1:+.1%}' for i in (1,2)])
    local=rows('reuse')
    for arm in ('plain','reuse'):
        a=[r for r in local if r['arm']==arm]
        assert sum(int(x['first']) for x in a)==15
        print(arm,'calls, tokens, local seconds',sum(int(x['calls']) for x in a),
              sum(int(x['tokens']) for x in a),round(sum(float(x['seconds']) for x in a),4))
    units=set(r['unit'] for r in local)
    assert len(units)==30 and len(local)==60
    for key in units:
        pair=[x for x in local if x['unit']==key]
        assert {x['arm'] for x in pair}=={'plain','reuse'}
        assert len({(x['reply'],x['selected']) for x in pair})==1
    print('All 30 paired responses and final choices agree.')


if __name__=='__main__':
    verify()
