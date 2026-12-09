# CEC-Factoring

Marco experimental de factorización mediante decisiones de existencia, aritmética modular y estimación de orden. La ruta de intervalos permite comprobar circuitos exactos pequeños. La ruta espectral proporciona un algoritmo cuántico ideal polinómico bajo la promesa de que N=pq con primos impares distintos p<q<2p. La realización numérica usa memoria exponencial. La ventaja física frente a los mejores algoritmos conocidos sigue abierta.

**Resultado de la auditoría.** Para la ruta recursiva basta medir una fase por sesión. El denominador recuperado restringe la suma de los factores a través de la función de Euler. A error fijo bastan O(1) sesiones en la cota de peor caso sobre entradas prometidas. Con multiplicación modular reversible de coste cuadrático esto da O(n³) puertas ideales. La prueba, los antecedentes, los límites de la comparación y los resultados adversariales se encuentran en [el dictamen científico](AUDITORIA.md).

## Ejecución local

Desde la raíz, con Python 3.11 o 3.12:

~~~sh
python -m pip install -r spectral/requirements.txt
python -m demo.run 10001 --known-composite
OPENBLAS_NUM_THREADS=1 python -m recursive.orden 31877 --seed 11 --delta 1/10
OPENBLAS_NUM_THREADS=1 python recursive/congruencias.py 31877 --seed 11
OPENBLAS_NUM_THREADS=1 python -m recursive.controles
~~~

La promesa de composición solo garantiza la presencia de un divisor en el dominio completo. La promesa espectral además fija la familia de entradas. Ningún comando anterior recibe p, q ni su orden. Cada factor devuelto se verifica exactamente. Un resultado inconcluso deja abierta la factorización.

## Componentes y costes

| Componente | Qué calcula | Coste o restricción dominante |
|---|---|---|
| [Intervalos](cec_factor/) y [demo](demo/) | Existencia exacta ideal en bloques de cuatro y localización por bisección | Hasta un número exponencial de posiciones. La preparación clásica ya permite decidir cada bloque. |
| [Invariantes](invariants/) | Productos de intervalos, mcd, suavidad y traza | El mcd de un intervalo detecta no unidades. En prefijos identifica el menor factor. |
| [Orden](spectral/) | Fase iterativa de una base elevada a una potencia y acumulación de denominadores | La separación de factores depende de la base. |
| [Congruencias conjuntas](recursive/congruencias.py) | Dos fases sobre el mismo registro de trabajo | El reinicio completo es válido al final del par. |
| [Congruencias de orden](recursive/orden.py) | Una fase y actualización clásica con la función de Euler | Reinicio completo después de cada fase. La opción delta fija el presupuesto ideal de todo el intento. |
| [Recursos](resource_model/) | Planificación por etapas y error de decisiones booleanas | Requiere capacidad, duración, dependencia y modelo de error explícitos. |
| [Integración IBM](ibm_experiment/) | Circuito dinámico para orden de una base fija, con plan y simulador de ruido | Compilación local comprobada. La ejecución de la variante adaptativa completa en QPU está pendiente. |

## Estado matemático

Sean L=⌈√N⌉, U=⌊√(9N/8)⌋ y a=(p+q)/2. Sea M un divisor acumulado del exponente Λ=mcm((p−1)/2,(q−1)/2) del grupo de cuadrados. Inicialmente M=1. Se escoge una base uniforme entre 1 y N−1. Un mcd propio termina la ejecución por vía clásica. Para una unidad se estima una fase de la multiplicación por g^(2M) a partir de |1⟩. Un denominador correctamente reconstruido s divide Λ/M. Se actualiza M a Ms.

Con h=mcd(2M,N−1), la coordenada a satisface a ≡ (N+1)/2 (mod Mh). Se cuentan exactamente sus representantes en [L,U]. Si solo queda uno, se verifica si a²−N es un cuadrado y si (a−b)(a+b)=N con factores propios. Un dato de fase puede ser incorrecto. El controlador limita el número de intentos y reinicia el acumulador ante una restricción vacía o una verificación fallida. Se conservan exclusivamente datos clásicos entre sesiones.

La cota cúbica usa n=bit_length(N), error global fijo, puertas lógicas, ancillas y aritmética reversible adecuada. El ancho, la latencia de realimentación, la profundidad máxima, las puertas totales, las repeticiones, los qubits físicos y el tiempo transcurrido son recursos distintos. El núcleo CRT particular usa nueve hilos. El marco admite anchura variable.

## Verificación y controles

~~~sh
export OPENBLAS_NUM_THREADS=1
python -m unittest discover -s tests -v
python -m unittest resource_model.test_model demo.test_demo -v
python -m unittest discover -s invariants -v
python -m unittest discover -s spectral -v
python -m unittest discover -s recursive -v
python benchmark.py
python -m pip install -r ibm_experiment/requirements-ibm.txt
python -m unittest discover -s ibm_experiment -v
python ibm_experiment/ruido.py
python ibm_experiment/ejecutar.py --modo plan --n 10001 --semiprime
~~~

El experimento reproducible para 31877 y semilla 11 verifica 127 × 251. Con delta=1/10 la variante de orden usa una sesión de 35 bits de fase. El mismo dominio admite una comprobación clásica de solo seis candidatos después de aplicar la paridad. El caso ilustra el funcionamiento del controlador. Para comparar algoritmos hacen falta tamaños crecientes, una distribución de entradas y presupuestos comparables de éxito y coste.

Las instrucciones para un experimento IBM con credenciales propias se encuentran en [la guía de integración](ibm_experiment/README.md). Las pruebas del repositorio se pueden ejecutar sin enviar trabajos físicos.
