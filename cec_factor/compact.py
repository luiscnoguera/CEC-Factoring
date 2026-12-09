"""Command line for temporal compaction; baseline remains python -m cec_factor."""
import argparse,json
from fractions import Fraction
from pathlib import Path
from .temporal import Temporal,fermat_segments
from .quantum import ideal_segment,circuit,qasm
from .ibm import IBM

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('N',type=int);p.add_argument('--known-composite',action='store_true')
    p.add_argument('--interval',nargs=2,type=int,metavar=('LO','HI'))
    p.add_argument('--max-segments',type=int,default=100000)
    p.add_argument('--ibm',action='store_true');p.add_argument('--backend');p.add_argument('--shots',type=int,default=100)
    p.add_argument('--max-jobs',type=int,default=20);p.add_argument('--agreement',default='1/2')
    p.add_argument('--export-a',nargs='+',type=int);p.add_argument('--output',type=Path)
    a=p.parse_args()
    if a.export_a is not None:
        if a.ibm or a.output is None:p.error('export requires --output and no --ibm')
        a.output.mkdir(parents=True,exist_ok=True)
        ss=fermat_segments(a.N,a.export_a)
        for i,s in enumerate(ss):(a.output/f'segment_{i:04d}.qasm').write_text(qasm(circuit(s)))
        print(json.dumps(dict(segments=len(ss),qubits=9)));return
    ev=IBM(a.backend,a.shots,a.max_jobs,Fraction(a.agreement)) if a.ibm else ideal_segment
    s=Temporal(a.N,ev,min(a.max_segments,a.max_jobs) if a.ibm else a.max_segments)
    r=s.locate(a.known_composite,*(a.interval or (2,None)))
    r.update(N=a.N,interval_queries=s.queries,blocks=s.blocks,segment_evaluations=s.executions,positions=s.positions,cache_hits=s.cache_hits,model='statistical hardware; negative not certified' if a.ibm else 'exact ideal simulation')
    if a.ibm:r['job_ids']=ev.jobs
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
