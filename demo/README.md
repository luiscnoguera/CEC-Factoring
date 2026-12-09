# CEC-Factoring — prueba experimental V0.4-demo

**Objetivo:** probar el controlador de bisección, la compactación adaptativa y la reutilización de nueve qubits de circuito en un problema pequeño completo. Es una prueba de concepto, no un algoritmo de factorización polinómico ni una demostración de ventaja cuántica.

## 1. Ejecutar sin cuenta IBM (Python 3.10+)

Desde la carpeta raíz del proyecto, sin instalar ningún paquete adicional:

```sh
python -m demo.run 10001 --known-composite
python -m unittest demo.test_demo -v
```

El número debe estar entre 4 y 20000. Con `--known-composite` el usuario promete que es compuesto; si no se sabe, omitir esa opción para incluir una consulta de existencia inicial. No introducir los factores. El informe se guarda en `demo_result.json`; usa `--output otro.json` para conservar varios experimentos.

## 2. Ejecutar en hardware físico IBM Quantum

Usa un entorno de Python compatible con el SDK de IBM (recomendado 3.11). Instala las dependencias:

```sh
python -m pip install -r requirements-ibm.txt
python -m demo.run 10001 --known-composite --ibm
```

Se solicitará la clave API de forma oculta. El programa no la guarda en archivos ni la imprime. Obtén la clave y verifica que tienes acceso a un procesador en https://quantum.cloud.ibm.com/. Si tu cuenta necesita una instancia específica, configura la variable `IBM_QUANTUM_INSTANCE` con la instancia que te proporciona IBM. También puedes usar una cuenta previamente configurada con `--saved-account` o la variable de entorno `IBM_QUANTUM_API_KEY`. No pegues claves en GitHub ni las compartas. La opción `--backend NOMBRE` permite seleccionar el dispositivo; si no se especifica, se solicita uno operativo, real, con al menos nueve qubits.

El comando `--ibm` autoriza envíos de trabajos que pueden consumir cuota. Por defecto se permiten como máximo 40 intentos de trabajos, 400 circuitos y 101 shots por circuito, incluida la comprobación inicial. Las opciones `--max-jobs`, `--max-segments`, `--shots` y `--agreement` permiten limitar el experimento. Para el control recomendado, el recorrido ideal empleó 4 grupos y 28 circuitos (2,828 shots si el hardware sigue el mismo recorrido con 101 shots). El recorrido real puede cambiar debido al ruido. No se promete un tiempo real. No hay sustitución silenciosa por simulación. El SDK y la API no fueron ejecutados contra un backend real; el adaptador pasó una prueba simulada de su interfaz.

## 3. Fundamento matemático y protocolo

El intervalo inicial de divisores es [2,isqrt(N)+1) en notación semiabierta. Para N impar, cada consulta elige entre los candidatos directos y los supervivientes del filtro CRT de Fermat, según el recuento exacto menor. Para N par se usa la representación directa. La equivalencia de intervalos y los filtros necesarios están demostrados en la documentación V0.2/V0.3 del repositorio. Los intervalos vacíos tras el cribado dan cero sin enviar ningún circuito.

En un bloque de hasta cuatro candidatos, la codificación CRT y los anclajes inyectivos aseguran que todos los segmentos positivos se refieren a la misma posición. Cada segmento tiene cero o una posición marcada; la iteración de Grover de cuatro estados da un bit determinista en el modelo ideal. La conjunción de segmentos decide el bloque; la disyunción de bloques decide el intervalo. En lógica trivaluada, un cero excluye el bloque aunque otros segmentos sean inconclusos; un uno confirma un intervalo si un bloque está confirmado; un cero global exige excluir todos los bloques. En el caso contrario se devuelve inconcluso. Una consulta no puede descartar un intervalo por haber agotado el presupuesto.

El programa conserva la mitad izquierda si la respuesta es 1, la derecha si es 0, y se detiene si es inconclusa. Si inicialmente existe un divisor y las decisiones son correctas, tras K <= ceil(log2 C) preguntas, donde C es el tamaño inicial del dominio directo, queda un divisor. La elección adaptativa de representación para cada consulta no modifica su significado. El controlador mantiene solamente intervalos y bits, no un estado cuántico persistente; cada circuito se prepara independientemente. No se afirma que se elimine la decoherencia dentro de los circuitos. Agrupar segmentos independientes en un trabajo de Sampler reduce los envíos; no implica ejecución física simultánea ni reduce automáticamente el tiempo de QPU.

Se verifica el resultado por división y multiplicación exactas. La respuesta `verified_factor` certifica una pareja no trivial, aunque haya habido ruido. No certifica primalidad individual. Un resultado negativo físico no demuestra que N sea primo; un fallo o una ambigüedad se informa como inconcluso. El control inicial de un caso marcado y otro sin marcas comprueba el flujo de trabajo, no calibra estadísticamente todos los circuitos.

La generación clásica usa divisiones enteras o raíces enteras y residuos de cada candidato. No recibe los factores como entrada ni hace una búsqueda clásica de los factores para decidir qué mitad conservar, pero esa preparación permite un verificador clásico barato. Por ello no se trata de una aceleración frente a la factorización clásica. La compactación temporal general continúa abierta.

## 4. Resultado ideal reproducible para 10001

| Intervalo consultado (semiabierto) | Bit | Segmentos |
|---|---:|---:|
| [2,51) | 0 | 14 |
| [51,76) | 1 | 6 |
| [51,63) | 0 | 0 |
| [63,69) | 0 | 0 |
| [69,72) | 0 | 0 |
| [72,74) | 1 | 6 |
| [72,73) | 0 | 0 |

El intervalo final [73,74) contiene el factor 73; 10001/73=137. Son siete preguntas, 26 segmentos del decisor y dos controles, en cuatro grupos. Los cuatro ceros con cero segmentos proceden de un filtro modular exacto. No son resultados medidos en hardware.

Con 101 shots y umbral 0.65, hacen falta 66 votos coincidentes para aceptar una respuesta. Si los errores de cada shot fueran independientes, condicionados al historial, con probabilidad <=p de invertir el bit ideal de cada circuito completo, una decisión errónea **o inconclusa** tiene probabilidad <= Pr[Binomial(101,p)>=36]. Para hasta M segmentos intentados, la cota de unión es M por esa cola. Esta garantía es condicional; las correlaciones, deriva y sesgo sistemático no quedan cubiertos y no se supone que p esté calibrado. Un control positivo y otro negativo no bastan para demostrar el modelo de ruido.

## 5. Informe y pruebas

`demo_result.json` registra intervalos, representación elegida, número de candidatos, segmentos, hashes SHA-256 de los OpenQASM, resultados por segmento, duración observada local, recuentos de medición, profundidad y puertas nativas de dos qubits tras transpilar y los identificadores de trabajo cuando estén disponibles. `hardware_shots_requested` es el presupuesto de shots intentados, no una medición de uso facturado; `hardware_shots_returned` cuenta solamente las lecturas devueltas en los registros completos. Los grupos en el simulador no son trabajos de hardware.

Cinco pruebas locales: 1,581 equivalencias de intervalos, 11 controles sobre el dominio completo, ruta de 10001, agotamiento del presupuesto/inconclusos y adaptador IBM simulado. Véanse `tests.txt` y `test_demo.py`. El siguiente hito es ejecutar el control físico, medir los resultados reales, comparar la profundidad y errores de los segmentos y cuantificar la preparación clásica y el coste total. La arquitectura más ancha y el decisor general eficiente todavía no están demostrados.

Referencia de la API: https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/get-started-with-sampler (Sampler cliente de qiskit-ibm-runtime 0.50+).
