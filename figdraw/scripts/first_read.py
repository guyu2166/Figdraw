"""Grade first-draw readings. Independent readers' answer rubrics, no image similarity.
python first_read.py marks.json > scores.json
python first_read.py --self-test
"""
import argparse,json
from pathlib import Path

def vector(a,limits,step=1):
    if not isinstance(a,list) or len(a)!=len(limits):
        raise ValueError("Wrong rubric length")
    for v,m in zip(a,limits):
        if type(v) not in (float,int) or not (0<=v<=m) or v%step!=0:
            raise ValueError("Score out of range or off increment")
    return sum(a)

def grade(marks):
    if not isinstance(marks,dict) or not marks:raise ValueError('No cases')
    rows={}
    for k,s in marks.items():
        readers=s['readers']
        if not isinstance(readers,list) or len(readers)!=2:
            raise ValueError('Expected two independent readers')
        sums=[vector(v,(2,2,2)) for v in readers]
        read=sum(sums)/2
        audit=vector(s['audit'],(1,1,.5,.5,.5,.5),.5)
        if type(s['critical'])!=bool:raise ValueError('Critical must be true or false')
        total=min(read+audit,5 if s['critical'] else 10)
        rows[k]=dict(reader_totals=sums,read=read,audit=audit,total=total,
                     passed=total>=8 and read>=5,critical=s['critical'])
    return {'n':len(rows),'passed':sum(r['passed'] for r in rows.values()),
            'mean':sum(r['total'] for r in rows.values())/len(rows),
            'mean_read':sum(r['read'] for r in rows.values())/len(rows),'cases':rows}

def self_test():
    test=dict(readers=[[2,2,2],[2,2,2]],audit=[1,1,.5,.5,.5,.5],critical=False)
    assert grade({'A':test})['passed']==1
    test['critical']=True
    assert grade({'A':test})['mean']==5
    test['critical']=False
    test['readers']=[[2,1,1],[2,1,2]]
    s=grade({'A':test})
    assert s['mean']==8.5 and not s['passed']
    test['readers'][0][0]=1.5
    try:grade({'A':test})
    except ValueError:return
    raise AssertionError('Invalid rubric not caught')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('file',nargs='?')
    p.add_argument('--self-test',action='store_true')
    args=p.parse_args()
    if args.self_test:self_test();print("4 checks passed")
    elif args.file:print(json.dumps(grade(json.loads(Path(args.file).read_text(encoding='utf8'))),ensure_ascii=False,indent=2))
    else:p.error("Specify a file or --self-test")
