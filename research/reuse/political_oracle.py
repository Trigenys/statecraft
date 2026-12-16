"""Pinned Pref Voting reference on fictional, anonymous ballot fixtures; no country law."""
import json,sys
from pathlib import Path
from pref_voting.profiles import Profile
from pref_voting.scoring_methods import plurality,borda
def reference(rankings,counts):
    n=len(rankings[0]);first=[0]*n;score=[0]*n
    for order,count in zip(rankings,counts):
        assert sorted(order)==list(range(n)) and count>0
        first[order[0]]+=count
        for i,c in enumerate(order):score[c]+=(n-i-1)*count
    return [[i for i,v in enumerate(row) if v==max(row)] for row in (first,score)]
cases=[([[0,1,2],[1,0,2],[2,1,0]],[3,1,2]),([[0,1,2],[1,2,0],[2,0,1]],[2,2,2]),([[0,2,1],[1,2,0],[2,0,1]],[5,4,3])]
results=[]
for rankings,counts in cases:
    p=Profile(rankings,counts)
    actual=[list(map(int,plurality(p))),list(map(int,borda(p)))]
    assert actual==reference(rankings,counts)
    q=Profile(rankings[::-1],counts[::-1])
    assert actual==[list(map(int,plurality(q))),list(map(int,borda(q)))]
    results.append({'rankings':rankings,'counts':counts,'plurality':actual[0],'borda':actual[1]})
Path(sys.argv[1]).write_text(json.dumps({'status':'FICTIONAL_VOTING_ORACLE','cases':results,'limits':'Reference scoring only; no electoral law, seat allocation, certification or political persuasion.'},indent=2))
print('STATECRAFT_PREF_VOTING_OK',len(results))
