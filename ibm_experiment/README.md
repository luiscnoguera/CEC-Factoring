# CEC V0.6 — IBM Quantum experimental integration

Published after documentation review, not a live hardware validation. No project-wide qubit limit.

## Inicio rápido (Python 3.11 o 3.12)

Desde la raíz del repositorio:
```sh
cd ibm_experiment
python -m pip install -r requirements-ibm.txt
python ejecutar.py --n 15 --semiprime --dry-run
python ejecutar.py --n 15 --semiprime
```

La clave API se solicita sin eco en una terminal. El CRN de la instancia es recomendable; también puedes usar las variables privadas IBM_QUANTUM_API_KEY e IBM_QUANTUM_INSTANCE. No se escribe la clave en el archivo de resultados. No la compartas ni la guardes en Git. El programa selecciona un backend dinámico operativo con suficientes qubits, o verifica el indicado por --backend. Compila contra su target ISA y exige una confirmación explícita antes de enviar el trabajo. Registra job_id antes de esperar el resultado. Un trabajo real puede consumir cuota. El dry run remoto está sujeto a disponibilidad y permisos de IBM, puede tardar y no ejecuta la QPU; sus datos de prueba no se decodifican como factores ni mediciones físicas. La revisión documental no garantiza aceptación de la carga ni funcionamiento en hardware.

## Simulación y recursos

```sh
python -m pip install -r requirements-sim.txt
python ejecutar.py --modo sim --n 10001 --semiprime --shots 12
python ejecutar.py --modo plan --n 10001 --semiprime
python ruido.py
```

La opción --semiprime es una promesa externa de dos primos impares distintos. Sin ella se usa la cota general. Base 2 por defecto; --base permite cambiarla. Si el MCD inicial o el exponente conocido permiten una resolución clásica, se indica sin enviar trabajo cuántico. Los resultados reales contienen las medidas crudas y factores comprobados, o un resultado inconcluso (no una prueba de primalidad).

| N | Qubits abstractos | Bits de fase | Operaciones aritméticas X/MCX |
|---:|---:|---:|---:|
|15|5|4|18|
|21|6|5|1660|
|10001|30|23|190181|

La síntesis pequeña es exponencial y solo sirve como control de integración. La aritmética de anchura variable utiliza 2n+2 wires (registro, auxiliar, control y bandera). Los recuentos no incluyen la descomposición a puertas nativas, el enrutamiento ni el coste de mediciones y realimentación. El resultado de profundidad/tamaño ISA es de nivel superior; no es la duración física ni un conteo recursivo completo de las ramas dinámicas. Para N=10001, la opción --permitir-profundo es obligatoria para intentar compilar o enviar; se recomienda empezar por N=15. Puede ser rechazado o resultar demasiado ruidoso. No existe un límite de nueve qubits.

La estimación iterativa conserva el registro de trabajo coherente durante una muestra y recicla el control entre bits. El Sampler solicita inicialización antes de cada shot. Se usan condiciones de un solo bit sin anidación, sin mediciones ni reset dentro de condiciones. La cantidad de condiciones de feedback es m(m-1)/2; existen límites de electrónica de control y tamaño de trabajo independientes de la anchura. No se garantiza escalabilidad física.

## Aritmética y simulación

Para y<N y 0<k<N, la suma modular controlada marca y>=N-k, suma k módulo 2^n, resta N condicionalmente y limpia la bandera usando el hecho de que el resultado es menor que k precisamente si hubo reducción. Las comparaciones usan patrones disjuntos de prefijo. La multiplicación por una unidad c acumula cx mod N en un registro limpio, intercambia registros bajo control y limpia el antiguo x restando c^-1 veces el nuevo registro. Las operaciones son reversibles sobre el subespacio válido con auxiliares limpios. Se verificaron localmente 81,192 entradas de base de la aritmética y 4,096 entradas de la síntesis pequeña, incluidos controles inactivos y limpieza. No se afirma que las ancillas se mantengan limpias bajo ruido.

Para 10001 el modelo de ruido es por bloque abstracto: Z en el control, Pauli aleatorio en el registro, preparación y lectura imperfectas con feedback. Para circuitos pequeños, la simulación aplica fallos Pauli a operandos de X/MCX abstractas, no puertas nativas. No modela T1/T2, crosstalk, fugas ni calibraciones IBM; H y rotaciones son ideales. Las tasas de ambos modelos no son directamente comparables. En 30 intentos de 12 muestras para 10001, se obtuvieron 30/30 ideal, 30/30 ruido bajo, 25/30 moderado, 10/30 alto, y 9/30 con mediciones uniformes aleatorias. Los parámetros exactos están en ruido.py. El control aleatorio es esencial: el posprocesamiento puede encontrar factores fortuitamente; un factor válido no basta para demostrar interferencia ni ventaja cuántica. No se ha demostrado compactación temporal general.

## API oficial revisada (8 diciembre 2026)

- https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/initialize-account
- https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/execute-dynamic-circuits
- https://quantum.cloud.ibm.com/docs/en/api/qiskit-ibm-runtime/executor-sampler-sampler
- https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/sampler-input-output
- https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.primitives.BitArray
- https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/repetition-rate-execution

The client-side Sampler (Runtime 0.50+) supports dry_run and the named phase register. Qiskit bitstrings are read with bit zero at the right. The code uses the platform channel, optional instance CRN, dynamic-circuit filters and the documented ISA pass manager. Local development could not install Qiskit or Runtime, so SDK and physical compatibility remain unverified until automated/local SDK tests and user hardware execution succeed. No job has been submitted by the author in this environment.
