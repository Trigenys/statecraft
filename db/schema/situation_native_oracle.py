from itertools import product
from pathlib import Path
import sys
from succession_situation_reference import chart,VACANCY,APPOINT
def main():
    c=chart()
    events={'V':VACANCY,'A':APPOINT,'N':['CL','Noise','1']}
    with Path(sys.argv[1]).open('w',encoding='utf-8',newline='\n') as f:
        for length in range(1,7):
            for trace in product('VAN',repeat=length):
                state=c.initial(); result=[]
                for key in trace:
                    state=c.step(state,events[key],0)
                    result.append(state['office'])
                f.write(''.join(trace)+'\t'+','.join(result)+'\n')
if __name__=='__main__':main()
