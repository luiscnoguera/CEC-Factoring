import argparse,json
from pathlib import Path
from fractions import Fraction
from .factor import Search, segments
from .quantum import circuit,qasm,ideal_segment
from .ibm import IBM

def main():
    p=argparse.ArgumentParser(description='CEC-Factor: ideal CRT segments, optional experimental IBM execution')
    p.add_argument('N',type=int); p.add_argument('--known-composite',action='store_true')
    p.add_argument('--interval',nargs=2,type=int,metavar=('LO','HI'))
    p.add_argument('--max-segments',type=int,default=100000)
    p.add_argument('--ibm',action='store_true');p.add_argument('--backend');p.add_argument('--shots',type=int,default=100)
    p.add_argument('--max-jobs',type=int,default=20);p.add_argument('--agreement',default='1/2')
    p.add_argument('--export-qasm',type=Path)
    a=p.parse_args()
    if a.export_qasm:
        if a.ibm or not a.interval:p.error('export requires one block interval, without --ibm')
        ss=segments(a.N,*a.interval);a.export_qasm.mkdir(parents=True,exist_ok=True)
        for i,s in enumerate(ss):(a.export_qasm/f'segment_{i:04d}.qasm').write_text(qasm(circuit(s)))
        print(json.dumps({'segments':len(ss),'qubits':9}));return
    ev=IBM(a.backend,a.shots,a.max_jobs,Fraction(a.agreement)) if a.ibm else ideal_segment
    cap=min(a.max_segments,a.max_jobs) if a.ibm else a.max_segments
    s=Search(a.N,ev,cap);r=s.locate(*(a.interval or (2,None)),known_composite=a.known_composite)
    r.update(N=a.N,interval_queries=s.queries,blocks=s.blocks,segment_evaluations=s.executions,model='statistical hardware; zero not certified' if a.ibm else 'exact ideal simulation')
    if a.ibm:r['job_ids']=ev.jobs
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
