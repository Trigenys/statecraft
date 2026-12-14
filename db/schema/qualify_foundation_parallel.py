"""Independent foundation evidence lanes, no production activation."""
import argparse,json
from concurrent.futures import ThreadPoolExecutor
from qualify_foundation_authority import main as authority
from qualify_foundation_data import main as data
from qualify_foundation_physical import main as physical
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--lot',choices=('authority','data','physical','all'),default='all');args=p.parse_args()
    lanes={'authority':authority,'data':data,'physical':physical}
    selected=list(lanes) if args.lot=='all' else [args.lot]
    with ThreadPoolExecutor(max_workers=len(selected)) as pool:
        result=dict(zip(selected,pool.map(lambda name:lanes[name](),selected)))
    print(json.dumps({'status':'FOUNDATION_SUBSETS_NOT_ACCEPTED','lots':{k:{'checks':len(v),'results':v} for k,v in result.items()},'total':sum(map(len,result.values()))},indent=2))
