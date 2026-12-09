# CEC-Factoring

Marco experimental de factorización mediante decisiones de existencia, aritmética modular y estimación de orden. La ruta de intervalos permite comprobar circuitos exactos pequeños. La ruta espectral proporciona un algoritmo cuántico ideal polinómico bajo la promesa de que N=pq con primos impares distintos p<q<2p. La realización numérica usa memoria exponencial. La ventaja física frente a los mejores algoritmos conocidos sigue abierta.

**Resultado de la auditoría.** Para la ruta recursiva basta medir una fase por sesión. El denominador recuperado restringe la suma de los factores a través de la función de Euler. A error fijo bastan O(1) sesiones en la cota de peor caso sobre entradas prometidas. Con multiplicación modular reversible de coste cuadrático esto da O(n³) puertas ideales. La prueba, los antecedentes, los límites de la comparación y los resultados adversariales se encuentran en [el dictamen científico](AUDITORIA.md).

## Ecuación maestra de CEC

CEC organiza la factorización como una secuencia adaptativa de transformaciones algebraicas y sesiones cuánticas, con conservación exclusiva de información clásica entre sesiones independientes. El objetivo es optimizar conjuntamente el dominio, el presupuesto coherente, la anchura, el error y el tiempo total, sin imponer un número fijo de qubits.

### Compactación algebraica y espectral

Para la ruta de una fase, bajo la promesa $N=pq$ con primos impares distintos $p<q<2p$, definimos

$
\begin{aligned}
n&=\operatorname{bitlength}(N),&
a&=(p+q)/2,\\
L&=\lceil\sqrt N\rceil,&
U&=\lfloor\sqrt{9N/8}\rfloor,\\
\Lambda&=\operatorname{lcm}((p-1)/2,(q-1)/2).
\end{aligned}
$

Con $M_0=1$, en una trayectoria de reconstrucciones correctas se mantiene $M_j\mid\Lambda$. El estado clásico de compactación se obtiene exclusivamente a partir de $N$ y $M_j$:

$
\boxed{
\begin{aligned}
h_j&=\gcd(2M_j,N-1),\\
W_j&=M_jh_j,\\
c_j&=((N+1)/2-L)\bmod W_j,\\
C_j&=\max\left(0,1+\left\lfloor
\frac{U-L-c_j}{W_j}\right\rfloor\right),\\
B_j&=\left\lfloor\frac{N+1-2(L+c_j)}{2W_j}\right\rfloor.
\end{aligned}
}
$

La identidad auditada $2M_jh_j\mid\varphi(N)$ implica $a\equiv (N+1)/2\pmod{W_j}$. Los candidatos son $a=L+c_j+W_j k$, con $0\le k<C_j$. Para una base unidad $g_j$, una estimación de fase de $G_j=g_j^{2M_j}\bmod N$ aporta un denominador $s_j$; si se reconstruye correctamente, $s_j\mid\operatorname{ord}_N(G_j)\mid\Lambda/M_j\le B_j$.

$
\boxed{
\begin{aligned}
M_{j+1}&=M_js_j,\\
W_{j+1}&=M_{j+1}\gcd(2M_{j+1},N-1),\\
C_{j+1}&\le\left\lceil C_j/s_j\right\rceil,\\
\Lambda_{j+1}&=\Lambda_j/s_j,\qquad \Lambda_j=\Lambda/M_j,\\
B_{j+1}&\le\lfloor B_j/s_j\rfloor.
\end{aligned}
}
$

Aquí $\Lambda_j$ es el exponente del grupo imagen, no el orden de una base particular. La nueva progresión está contenida en la anterior. Para una misma base de orden $r$, la identidad correspondiente es $\operatorname{ord}(G^s)=r/\gcd(r,s)$. Una base fresca puede tener un orden individual mayor aun cuando el exponente del grupo imagen disminuya.

En una sesión activa, con $B_j\ge1$ y margen entero de precisión $t\ge2$, basta el presupuesto de bits de fase (y de multiplicaciones modulares controladas)

$
m_j=\max(1,\lceil\log_2(B_j^2)\rceil+t).
$

Si $s_j\ge2$ y se requiere otra sesión, el presupuesto disminuye al menos dos bits a $t$ fijo. Si $s_j=1$, no se garantiza progreso. Con $C_j=1$ se comprueba exactamente si $a^2-N$ es un cuadrado y si los factores recuperados son propios; no se acepta una restricción errónea como prueba de factorización.

| Término | Significado |
|---|---|
| $N,n$ | Entero de entrada y su longitud en bits. |
| $p,q,a,L,U$ | Factores desconocidos, coordenada de Fermat y extremos inclusivos públicos. |
| $\Lambda,\Lambda_j$ | Exponente del grupo de cuadrados y de su imagen por potencia $M_j$; magnitudes teóricas, no datos entregados al controlador. |
| $M_j$ | Divisor acumulado del exponente, inicialmente 1. |
| $h_j,W_j$ | Ampliación calculada por mcd y módulo efectivo de la congruencia de Fermat. |
| $c_j$ | Residuo canónico del desplazamiento $a-L$ módulo $W_j$. |
| $C_j$ | Número exacto de representantes en el intervalo de Fermat. |
| $g_j,G_j,s_j$ | Base muestreada, elemento cuya fase se estima y denominador reconstruido. |
| $B_j$ | Cota pública del orden residual, válida en historias correctas. |
| $m_j,t$ | Bits de fase presupuestados y margen de precisión. No son profundidad física ni cantidad de qubits. |

### Ecuación maestra de recursos y tiempo

Para $J$ etapas secuenciales, con barreras de dependencia, circuitos independientes de duración homogénea dentro de cada etapa, repeticiones seriales asignadas a cada circuito y costes no solapados:

$
\boxed{
T_{\mathrm{CEC}}=T_{\mathrm{prep}}+
\sum_{j=1}^{J}\left[
\left\lceil\frac{S_j}{P_j}\right\rceil R_j\tau_j+
T_{c,j}+L_j\right]+T_{\mathrm{verify}}
}
$

Si los shots independientes se pueden distribuir libremente entre procesadores compatibles, el término cuántico se sustituye por $\lceil S_j R_j/P_j\rceil\tau_j$. Para duraciones heterogéneas o solapamiento de tareas se requiere un plan de ejecución basado en dependencias y capacidad. Las etapas adaptativas no se pueden paralelizar como si sus entradas fueran conocidas de antemano.

$
\begin{aligned}
1\le P_j&\le\lfloor Q/w_j\rfloor,\\
A_{\mathrm{shots}}&=\sum_{j=1}^{J}S_jR_j,\\
G_{\mathrm{total}}&=\sum_{j=1}^{J}S_jR_jG_j,\\
D_{\mathrm{pico}}&=\max_{1\le j\le J}D_j.
\end{aligned}
$

| Término | Significado y unidad |
|---|---|
| $J$ | Número de etapas de planificación, incluidas las repeticiones de etapas y los intentos fallidos. |
| $S_j$ | Circuitos independientes de la etapa; no confundir con el número total de shots. |
| $R_j$ | Repeticiones por circuito (shots). Las muestras de fase son estocásticas, no votos de un bit determinista. |
| $P_j$ | Capacidad paralela realmente utilizable en la etapa, limitada también por conectividad y electrónica de control. |
| $Q,w_j$ | Qubits disponibles y requeridos por circuito, incluidos auxiliares y sobrecoste de corrección de errores cuando corresponda; ambos expresados en la misma clase de qubits. |
| $\tau_j$ | Duración de un shot en segundos, incluyendo ejecución, medición, realimentación y reinicio asignados a ese shot. |
| $T_{\mathrm{prep}}$ | Tiempo de preparación clásica inicial y construcción de datos. |
| $T_{c,j}$ | Tiempo de reconstrucción, aritmética clásica y adaptación a la etapa siguiente. |
| $L_j$ | Latencia adicional de cola, transporte, planificación o compilación, sin duplicar costes ya contabilizados. No confundir con el extremo de Fermat $L$. |
| $T_{\mathrm{verify}}$ | Tiempo de verificación exacta final, si no está incluido en los otros términos. |
| $G_j,G_{\mathrm{total}}$ | Puertas por circuito y puertas ejecutadas, para una biblioteca de puertas especificada y circuitos homogéneos por etapa. |
| $D_j,D_{\mathrm{pico}}$ | Profundidad coherente por circuito y máxima por ejecución, en capas de puertas especificadas; puede expresarse separadamente en tiempo. |
| $A_{\mathrm{shots}}$ | Número total de ejecuciones individuales. No equivale al número de jobs IBM. |

### Fiabilidad y complejidad

El presupuesto conservador de error, para un techo de trayectoria y desviaciones condicionales por shot completo, es

$
\boxed{\sum_{j=1}^{J}(\epsilon_j+S_jR_j\eta_j)\le\delta}
$

donde $\epsilon_j$ es el fallo ideal de la política completa de la etapa, $\eta_j$ acota la distancia de variación total condicional de un shot físico respecto a su distribución ideal y $\delta$ es la tolerancia global de fallo, incluida la abstención. No se obtiene $\eta_j$ directamente de la tasa de error de una puerta. Para decisiones booleanas deterministas, con error independiente por shot $p_j<1/2$, la mayoría de $R_j$ shots impares tiene fallo a lo sumo $\exp[-2R_j(1/2-p_j)^2]$; esta regla no se aplica directamente a estimación de fase.

La auditoría demuestra para la ruta de una fase, con $k\ge2$ muestras presupuestadas y $t\ge2$:

$
P_{\mathrm{fallo,ideal}}\le 4(3/4)^{k-2}
+\frac{k}{2(2^{t-1}-1)}.
$

Se eligen $k,t$ para reservar el error de reconstrucción y saturación; una implementación con síntesis aproximada o ruido debe reservar además sus propias contribuciones al presupuesto global. A tolerancia ideal fija, $k=O(1)$, $t=O(1)$ y $m_j=O(n)$. Suponiendo multiplicación modular reversible uniforme de $O(n^2)$ puertas de aridad acotada y espacio lineal:

$
\boxed{
G_Q=O(n^3),\qquad
S_{\mathrm{ideal}}=O(1),\qquad
w_{\mathrm{lógico}}=O(n).
}
$

Son cotas del algoritmo ideal sobre cada entrada prometida, no del simulador clásico de memoria exponencial ni del compilador IBM actual. La cantidad constante de sesiones no significa profundidad constante. Los detalles de prueba y la contabilidad de síntesis se encuentran en [AUDITORIA.md](AUDITORIA.md).

### Objetivo de optimización

$
\boxed{
\begin{aligned}
&\min_{\text{política adaptativa}} T_{\mathrm{CEC}}\\
&\text{sujeto a:}\quad
\Pr(\text{factor propio verificado})\ge1-\delta,\\
&w_j\le Q,\quad D_j\le D_{\mathrm{admisible},j},\\
&\text{presupuesto global de error y dependencias satisfechos}.
\end{aligned}
}
$

$D_{\mathrm{admisible},j}$ es un límite de coherencia de diseño, medido en la misma unidad que $D_j$. En la ruta de Fermat, una restricción correcta con un solo candidato permite la verificación final; un mcd propio también puede terminar antes. Si los costes son aleatorios, el objetivo puede expresarse como esperanza del tiempo bajo una política con presupuesto de fallo, reportando además un límite o cuantil de coste. Las abstenciones, los reinicios y los intentos sin progreso se contabilizan. No hay un límite artificial de anchura.

### Comparación de recursos

El control reproducible $N=31877$, semilla 11 y $\delta=0.1$ muestra 97 bloques controlados en dos sesiones para el controlador conjunto frente a 35 bloques en una sesión para el controlador auditado de una fase: una reducción del 63.92% en ese control ideal. El dominio admite también seis comprobaciones clásicas de raíz después de aplicar la paridad.

La cota cúbica coincide con la escala de puertas de una formulación convencional de Shor con multiplicador cuadrático. La ecuación maestra permite estudiar condiciones de ventaja parcial: una sesión posterior requiere menos bloques que una referencia fija de $b$ bloques si $m_j<b$. No demuestra una ventaja temporal total: deben cobrarse todas las sesiones previas, el coste de adquirir $M_j$, la compilación, los errores y el procesamiento clásico, y comparar con Shor optimizado, Ekerå–Håstad y Regev bajo la misma probabilidad de éxito. Véanse los antecedentes y los controles adversariales en [el dictamen científico](AUDITORIA.md).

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
