"""CEC V0.6 experiment. Credentials only in environment or hidden terminal prompt."""
import argparse, getpass, json, os, sys, math
from pathlib import Path
from spectral import parameters,recover,split
from arith import stages,small_stages

def layout(N,a,K,semiprime,method):
    B,m,_=parameters(N,K,semiprime)
    n=N.bit_length(); small=method=='small' or (method=='auto' and N<=35)
    if small and N>128:raise ValueError('small synthesis is exponential; use arithmetic')
    w=n+1 if small else 2*n+2;ctl=n if small else 2*n
    gs=(small_stages if small else stages)(N,pow(a,K,N),m)
    return B,m,w,ctl,gs,'small' if small else 'arithmetic'

def circuit(N,a,K,semiprime,method):
    from qiskit import QuantumCircuit,QuantumRegister,ClassicalRegister
    B,m,w,ctl,gs,method=layout(N,a,K,semiprime,method)
    q=QuantumRegister(w,'q'); phase=ClassicalRegister(m,'phase');qc=QuantumCircuit(q,phase)
    qc.x(q[0])
    for j,block in enumerate(gs):
        qc.h(q[ctl])
        for cs,t in block:
            if not cs:qc.x(q[t])
            elif len(cs)==1:qc.cx(q[cs[0]],q[t])
            else:qc.mcx([q[c] for c in cs],q[t])
        for i in range(j):
            with qc.if_test((phase[i],1)):
                qc.p(-2*math.pi/(1<<(j+1-i)),q[ctl])
        qc.h(q[ctl]);qc.measure(q[ctl],phase[j])
        if j+1<m:qc.reset(q[ctl])
    return qc,B,m,w,method

def persist(path,data):
    Path(path).write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

def decode(N,a,K,B,m,ys):
    if not ys:return {'factor_pair':None,'samples_consumed':0,'verified':False}
    it=iter(ys);f,k,R=recover(N,a,K,B,m,lambda:next(it),len(ys))
    ok=f is not None and 1<f[0]<N and f[0]*f[1]==N
    return {'factor_pair':list(f) if ok else None,'samples_consumed':k,'accumulator':str(R),'verified':ok}

def read_measurements(pub,m):
    # IBM Sampler BitArray strings place bit zero on the right.
    strings=pub.data.phase.get_bitstrings()
    if any(len(s)!=m or set(s)-{'0','1'} for s in strings):
        raise ValueError('invalid phase register output')
    return [int(s,2) for s in strings]

def submit(sampler,isa,shots,data,path,dry_run=False):
    # A dry run may return randomized placeholders, never physical evidence.
    data.update(status='submitting',dry_run=dry_run,verified=False,factor_pair=None)
    persist(path,data)
    job=sampler.run([isa],shots=shots,dry_run=dry_run)
    data.update(job_id=job.job_id(),status='submitted')
    persist(path,data);print('Job ID:',data['job_id'],flush=True)
    result=job.result()
    if dry_run:
        data.update(status='dry_run_completed',physical_measurements=False,
                    dry_run_metadata=str(result[0].metadata))
        persist(path,data)
        return None
    ys=read_measurements(result[0],data['phase_bits'])
    if len(ys) != shots:
        raise ValueError('unexpected number of phase readouts')
    data.update(status='completed',physical_measurements=True)
    return ys

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--modo',choices=['ibm','sim','plan'],default='ibm')
    ap.add_argument('--n',type=int,default=15);ap.add_argument('--base',type=int,default=2)
    ap.add_argument('--semiprime',action='store_true',help='promesa: producto de dos primos impares distintos')
    ap.add_argument('--shots',type=int,default=32);ap.add_argument('--backend')
    ap.add_argument('--metodo',choices=['auto','small','arithmetic'],default='auto')
    ap.add_argument('--error',type=float,default=.01);ap.add_argument('--lectura',type=float,default=.01);ap.add_argument('--reset-error',type=float,default=.005)
    ap.add_argument('--seed',type=int,default=2026);ap.add_argument('--salida',default='resultado.json')
    ap.add_argument('--permitir-profundo',action='store_true',help='permite intentar compilar circuito grande; no garantiza que el backend lo acepte')
    ap.add_argument('--dry-run',action='store_true',help='validacion remota de IBM sin ejecutar en QPU; acceso sujeto a la cuenta')
    args=ap.parse_args();N=args.n;a=args.base;K=2
    if N<3 or not 1<a<N or args.shots<1 or not all(0<=x<=1 for x in (args.error,args.lectura,args.reset_error)):
        ap.error('N>=3, 1<base<N, shots>=1 y tasas en [0,1]')
    if args.semiprime and (N<15 or N%2==0):
        ap.error('la promesa requiere un producto de primos impares distintos')
    if args.dry_run and args.modo!='ibm':ap.error('--dry-run requiere modo ibm')
    d=math.gcd(a,N)
    if 1<d<N:
        data={'N':N,'mode':'classical_gcd','factor_pair':[d,N//d],'verified':True};persist(args.salida,data);print(data);return
    if pow(a,K,N)==1:
        f=split(N,a,K);data={'N':N,'mode':'classical_verified_exponent','factor_pair':f,'verified':f is not None};persist(args.salida,data);print(data);return
    B,m,w,ctl,gs,method=layout(N,a,K,args.semiprime,args.metodo)
    g=sum(map(len,gs));data={'N':N,'base':a,'K':K,'mode':args.modo,'semiprime_promise':args.semiprime,'B':B,'phase_bits':m,'register_wires':w,'arithmetic_X_MCX':g,'synthesis':method,'shots_requested':args.shots}
    print(json.dumps(data,indent=2),flush=True)
    if args.modo=='plan':persist(args.salida,data);return
    if args.modo=='sim':
        import numpy as np
        from ruido import GateNoise,NoisyPhase
        noise=(args.error,args.lectura,args.reset_error);u=pow(a,K,N)
        if w<=12:
            p=GateNoise(N,u,m,*noise,small=method=='small');data['noise_model']='logical_gate_Pauli'
        else:
            p=NoisyPhase(N,u,m,*noise);data['noise_model']='abstract_block_Pauli'
        rng=np.random.default_rng(args.seed);ys=[p.sample(rng) for _ in range(args.shots)]
        data['noise_parameters']=noise;data['seed']=args.seed
    else:
        if g>10000 and not args.permitir_profundo:
            sys.exit('Circuito profundo: no enviado. Usa N=15 como prueba; --permitir-profundo solo para experimentar con compilación y presupuesto.')
        try:
            from qiskit.transpiler import generate_preset_pass_manager
            from qiskit_ibm_runtime import QiskitRuntimeService
            from qiskit_ibm_runtime.executor_sampler import Sampler
        except ImportError:
            sys.exit('Instala primero: python -m pip install -r requirements-ibm.txt')
        token=os.getenv('IBM_QUANTUM_API_KEY')
        if not token:
            if not sys.stdin.isatty():sys.exit('Define IBM_QUANTUM_API_KEY en el entorno privado.')
            token=getpass.getpass('Clave API IBM (oculta): ')
        instance=os.getenv('IBM_QUANTUM_INSTANCE')
        if instance is None and sys.stdin.isatty():instance=input('CRN de instancia IBM (Enter para selección automática): ').strip()
        if not token:sys.exit('Clave vacía; no se envió ningún trabajo.')
        try:
            kwargs={'channel':'ibm_quantum_platform','token':token}
            if instance:kwargs['instance']=instance
            service=QiskitRuntimeService(**kwargs)
        except Exception as e:
            sys.exit('No se pudo autenticar: '+type(e).__name__+'. Verifica tus credenciales sin compartirlas.')
        finally:
            del token
        filters=dict(operational=True,simulator=False,dynamic_circuits=True,min_num_qubits=w,use_fractional_gates=False)
        if args.backend:
            matches=service.backends(name=args.backend,**filters)
            if not matches:sys.exit('Backend no disponible o incompatible con ancho/circuitos dinámicos.')
            backend=matches[0]
        else:backend=service.least_busy(**filters)
        qc,_,_,_,_=circuit(N,a,K,args.semiprime,args.metodo)
        isa=generate_preset_pass_manager(backend=backend,optimization_level=1,seed_transpiler=args.seed).run(qc)
        data.update({'backend':backend.name,'isa_depth':isa.depth(),'isa_size':isa.size(),'isa_top_level_operations':dict(isa.count_ops()),'feedback_conditions':m*(m-1)//2})
        print(json.dumps(data,indent=2),flush=True)
        question='Enviar validación remota (sin ejecución QPU)? [s/N] ' if args.dry_run else 'Enviar trabajo real a IBM y consumir cuota? [s/N] '
        if input(question).strip().lower()!='s':
            data['status']='cancelled';persist(args.salida,data);sys.exit('Cancelado; no se envió trabajo.')
        sampler=Sampler(mode=backend)
        sampler.options.execution.init_qubits=True
        ys=submit(sampler,isa,args.shots,data,args.salida,dry_run=args.dry_run)
        if ys is None:
            print('Validación remota finalizada; sin mediciones físicas ni factorización.')
            return
    data['measurements']=ys;data['shots_received']=len(ys)
    data.update(decode(N,a,K,B,m,ys));persist(args.salida,data)
    print('Factores verificados:' if data['verified'] else 'Inconcluso:',data['factor_pair'])
    print('Resultados:',args.salida)
if __name__=='__main__':main()
