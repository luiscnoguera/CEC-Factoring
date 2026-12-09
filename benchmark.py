"""Small reproducible ideal comparison; no hardware or cryptographic benchmark."""
import json
from cec_factor.factor import Search
from cec_factor.temporal import Temporal

def run():
    rows=[]
    for N in (5959,8051,10403,1010707,5048027):
        s=Search(N);a=s.locate(known_composite=True)
        t=Temporal(N);b=t.locate(True)
        for r in (a,b):
            assert r['decision']==1 and 1<r['factor'][0]<=r['factor'][1]<N
            assert r['factor'][0]*r['factor'][1]==N
        rows.append(dict(N=N,baseline_queries=s.queries,baseline_blocks=s.blocks,
                         baseline_segments=s.executions,temporal_queries=t.queries,
                         temporal_blocks=t.blocks,temporal_segments=t.executions,
                         factors=b['factor']))
    return rows

if __name__=='__main__':print(json.dumps(run(),indent=2))
