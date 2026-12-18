# Glosario de verificación de concurrencia con TLA+ y TLC

Dos procesos comprueban que una impresora está libre antes de usarla. ¿Basta esa comprobación para que nunca la usen al mismo tiempo? **TLA+** permite escribir qué observa cada proceso y en qué pasos puede actuar. **TLC** explora un modelo de esa especificación para comprobar, entre otras propiedades, si los dos pueden llegar a imprimir a la vez. El caso al final del glosario muestra los cuatro pasos que bastan para infringir esa regla.

## Índice

1. [Fundamentos de la verificación formal](#fundamentos-de-la-verificación-formal)
2. [Concurrencia y coordinación](#concurrencia-y-coordinación)
3. [Estados, acciones y notación de TLA+](#estados-acciones-y-notación-de-tla)
4. [Propiedades temporales y equidad](#propiedades-temporales-y-equidad)
5. [PlusCal y las herramientas de TLA+](#pluscal-y-las-herramientas-de-tla)
6. [Exploración y diagnóstico con TLC](#exploración-y-diagnóstico-con-tlc)
7. [Caso de estudio de exclusión mutua](#caso-de-estudio-de-exclusión-mutua)

Los nombres en inglés permiten reconocer los términos en la documentación y en los mensajes de TLC. Las fórmulas se escriben con la notación ASCII que acepta un archivo `.tla`.

## Fundamentos de la verificación formal

- **Abstracción (*abstraction*).** Elección de los detalles que se representan para responder una pregunta. Para estudiar el acceso a la impresora basta con saber quién está imprimiendo. Para estudiar el orden de los trabajos habría que representar también la cola.
- **Especificación formal (*formal specification*).** Descripción matemática de los comportamientos permitidos. Puede admitir varios órdenes de ejecución para los mismos procesos.
- **Propiedad (*property*).** Requisito expresado como una afirmación verificable. «En cualquier estado hay a lo sumo un proceso imprimiendo» es una propiedad de la impresora.
- **Verificación formal (*formal verification*).** Comprobación mediante razonamiento matemático de que un sistema descrito formalmente cumple una propiedad. En TLA+, la afirmación `Spec => Prop` expresa que cada comportamiento admitido por `Spec` satisface `Prop`.
- **Validación del modelo (*model validation*).** Evaluación de si el modelo representa adecuadamente el sistema que se quiere estudiar. Si el dispositivo permite intercalar la consulta y la reserva, representarlas como una sola operación puede ocultar el defecto buscado.
- **Verificación de modelos (*model checking*).** Análisis automático de un modelo frente a propiedades concretas. Un contraejemplo permite refutar la propiedad para ese modelo. El alcance de una comprobación satisfactoria depende de las instancias y los comportamientos que se exploraron.
- **Instancia del modelo (*model instance*).** Elección concreta de los parámetros de una especificación. Por ejemplo, se puede instanciar el conjunto de procesos con dos identificadores y después repetir la comprobación con tres.
- **Demostración deductiva (*deductive proof*).** Derivación de una propiedad a partir de definiciones, hipótesis y reglas lógicas. Puede cubrir cualquier número de procesos que satisfaga las hipótesis.
- **Refinamiento (*refinement*).** Relación entre dos especificaciones en la que todo comportamiento del diseño detallado, visto al nivel de abstracción elegido, está permitido por la especificación abstracta.
- **Correspondencia de refinamiento (*refinement mapping*).** Expresión de cada variable abstracta en términos del estado detallado. Por ejemplo, el conjunto abstracto de usuarios de un recurso puede obtenerse seleccionando los procesos cuya posición de control es `"usar"`.

Para profundizar en especificaciones, modelos y refinamiento, véanse [Lamport y colaboradores, *Specifying and Verifying Systems With TLA+*](https://lamport.azurewebsites.net/pubs/spec-and-verifying.pdf) y [Lamport, *The Temporal Logic of Actions*, sección sobre refinamiento](https://lamport.azurewebsites.net/pubs/lamport-actions.pdf).

## Concurrencia y coordinación

| Término | Definición y ejemplo |
| --- | --- |
| **Concurrencia (*concurrency*)** | Dos o más actividades pueden estar en curso durante intervalos que se solapan. Un solo núcleo puede alternar pasos de dos procesos concurrentes. |
| **Paralelismo (*parallelism*)** | Ejecución simultánea de operaciones, por ejemplo, en dos núcleos. La concurrencia también puede producir fallos cuando las operaciones se ejecutan por turnos. |
| **Proceso (*process*)** | Participante con identidad y estado de control propios. Puede representar un hilo, un nodo o un cliente, según el nivel de abstracción. |
| **Recurso compartido (*shared resource*)** | Dato o dispositivo al que acceden varios participantes. Su protocolo de acceso determina qué operaciones pueden interferir. |
| **Entrelazado o intercalación (*interleaving*)** | Orden global de pasos que conserva el orden interno de cada participante. Si cada proceso debe consultar antes de entrar, ambos pueden consultar antes de que entre cualquiera. |
| **Atomicidad (*atomicity*)** | Una operación es atómica al nivel elegido cuando se representa como un solo paso. Los demás procesos solo pueden observar el estado anterior o el posterior a ese paso. |
| **Granularidad (*granularity*)** | Tamaño de las operaciones consideradas atómicas. Separar la lectura y la escritura de un contador permite analizar qué ocurre si otro proceso actúa entre ellas. |
| **Planificador (*scheduler*)** | Mecanismo que elige qué participante avanza. En un modelo se pueden admitir todos los turnos habilitados y añadir las garantías de progreso que ofrezca el planificador real. |
| **No determinismo (*nondeterminism*)** | Existencia de varias opciones permitidas desde un mismo estado. Por ejemplo, cualquiera de los dos solicitantes puede obtener un recurso libre. El modelo puede dejar abierta la elección sin asignarle probabilidades. |
| **Condición de carrera (*race condition*)** | Fallo de corrección que depende del orden relativo de operaciones concurrentes. Puede ocurrir aun cuando cada lectura y cada escritura individual sea atómica. |
| **Actualización perdida (*lost update*)** | Dos procesos leen el mismo valor y escriben resultados calculados a partir de esa lectura. Si ambos leen 0 y escriben 1, uno de los dos incrementos desaparece. |
| **Sección crítica (*critical section*)** | Parte de la actividad de un proceso que requiere acceso exclusivo. Comprobar si puede entrar y salir de la sección también forma parte del protocolo que se debe verificar. |
| **Exclusión mutua (*mutual exclusion*)** | Propiedad que exige que, en cada estado alcanzable, haya como máximo un participante en la sección crítica. Un estado con la sección vacía cumple la propiedad. |
| **Cerrojo (*lock*, *mutex*)** | Mecanismo que concede acceso exclusivo a su titular hasta la liberación. Modelar la adquisición como atómica exige que el mecanismo representado ofrezca esa garantía. |
| **Semáforo (*semaphore*)** | Mecanismo que administra permisos. Adquirir uno requiere disponibilidad y consume un permiso en el mismo paso atómico. Liberarlo devuelve un permiso. |
| **Paso de mensajes (*message passing*)** | Coordinación mediante envío y recepción. Un canal FIFO puede modelarse con una secuencia. Si el sistema permite pérdidas o reordenamiento, esos sucesos requieren acciones explícitas. |
| **Interbloqueo (*deadlock*)** | Situación en la que los participantes implicados quedan imposibilitados para avanzar. Ocurre, por ejemplo, si cada uno retiene un recurso que el otro necesita. Si un tercer proceso sigue activo, el bloqueo parcial puede pasar inadvertido en el chequeo global de TLC. |
| **Bloqueo activo (*livelock*)** | Los participantes ejecutan pasos, pero sus interacciones impiden el progreso requerido. Dos clientes pueden cederse el turno una y otra vez sin usar la impresora. |
| **Inanición (*starvation*)** | Un participante espera indefinidamente mientras otros siguen obteniendo servicio. La impresora puede estar ocupada con frecuencia y, aun así, dejar sin atender siempre al mismo cliente. |

Para ver cómo el tamaño de un paso cambia un algoritmo de exclusión mutua y cómo se expresa la ausencia de inanición, véanse [*Mutual Exclusion*](https://lamport.azurewebsites.net/tla/tutorial/session8.html), [*Liveness*](https://lamport.azurewebsites.net/tla/tutorial/session9.html) y [Oracle, *Starvation and Livelock*](https://docs.oracle.com/javase/tutorial/essential/concurrency/starvelive.html). Para el caso de las actualizaciones perdidas, véase la [guía de concurrencia de Microsoft, apartado «Lost updates»](https://learn.microsoft.com/en-us/sql/relational-databases/sql-server-transaction-locking-and-row-versioning-guide?view=sql-server-ver17).

## Estados, acciones y notación de TLA+

- **TLA (*Temporal Logic of Actions*).** Lógica temporal de acciones. Permite razonar sobre lo que es cierto en un estado, lo que cambia en un paso y lo que se cumple a lo largo de un comportamiento.
- **TLA+.** Lenguaje de especificación que combina TLA, lógica de predicados y teoría de conjuntos. Permite formular tanto el diseño como las propiedades que debe cumplir.
- **Módulo (*module*).** Unidad de especificación con nombre, declaraciones y definiciones. Con `EXTENDS FiniteSets` un módulo incorpora, entre otros operadores, `Cardinality`, que cuenta los elementos de un conjunto finito.
- **Constante (`CONSTANT`).** Parámetro cuyo valor permanece fijo dentro de una instancia. Por ejemplo, `Proc` puede denotar el conjunto de participantes.
- **Supuesto (`ASSUME`).** Condición que deben cumplir los parámetros o definiciones. Por ejemplo, `ASSUME Proc # {}` exige al menos un participante. TLC comprueba los supuestos aplicables al modelo.
- **Variable de estado (`VARIABLE`).** Componente que puede tomar valores diferentes a lo largo de un comportamiento. Una variable `pc` puede guardar la posición de cada proceso.
- **Estado (*state*).** Asignación de un valor a cada variable de estado. Si la única variable es `pc`, el valor completo de esa función describe la situación de todos los procesos en ese instante.
- **Predicado de estado (*state predicate*).** Fórmula cuyo valor de verdad se determina con un solo estado. Por ejemplo, `pc[p] = "usar"` indica si el proceso `p` usa la impresora.
- **Predicado inicial (`Init`).** Fórmula que caracteriza los estados desde los cuales puede comenzar una ejecución. Puede admitir uno o varios.
- **Acción (*action*).** Fórmula que relaciona un estado actual con un posible estado siguiente. Se cumple para un par de estados cuando ese paso está permitido.
- **Guarda (*guard*).** Condición que debe cumplirse para ejecutar una acción. En el paso de reservar, una guarda puede exigir que la impresora esté libre.
- **Prima (`'`).** Marca el valor de una expresión en el estado siguiente. En `x' = x + 1`, el valor siguiente de `x` es igual al valor actual más uno. La igualdad impone una relación entre los dos estados.
- **Conservación (`UNCHANGED`).** `UNCHANGED y` equivale a `y' = y`. Si cambia `x` y debe conservarse `y`, la acción tiene que expresar esa conservación. Omitir una variable deja su valor siguiente sin determinar, salvo que otra parte de la fórmula lo restrinja.
- **Relación de transición (`Next`).** Acción que reúne los pasos permitidos. La disyunción `Entrar \/ Salir` admite un paso que cumpla cualquiera de las dos acciones.
- **Habilitación (`ENABLED A`).** Predicado verdadero si existe al menos un estado siguiente con el que el estado actual satisface la acción `A`. Una acción habilitada puede competir con otras por el siguiente turno.
- **Paso de tartamudeo o sin cambio observable (*stuttering step*).** Transición que conserva el valor de la expresión observada. Un proceso puede realizar trabajo interno mientras el estado visible de la impresora sigue igual.
- **Acción con tartamudeo (`[A]_v`).** Abreviatura de `A \/ UNCHANGED v`. La variante `<<A>>_v` exige que se cumpla `A` y cambie el valor de `v`.
- **Comportamiento (*behavior*).** Secuencia infinita de estados. Se puede representar una ejecución terminada repitiendo indefinidamente su estado final.
- **Especificación de comportamiento (`Spec`).** La forma habitual `Spec == Init /\ [][Next]_vars` exige comenzar en `Init` y cumplir `[Next]_vars` en cada paso. Por convención, `vars` agrupa las variables observadas. Se pueden añadir condiciones de equidad.

### Cómo leer los símbolos

| Notación ASCII | Lectura | Ejemplo |
| --- | --- | --- |
| `==`, `=`, `#` | Define un operador, compara igualdad, compara desigualdad. | `Libre == ocupados = {}` define cuándo el recurso está libre. |
| `/\`, `\/`, `~`, `=>` | Y, o, negación, implicación. | `P => Q` se incumple cuando `P` es verdadero y `Q` es falso. |
| `\in`, `{}` | Pertenencia y conjunto vacío. | `p \in Proc` indica que `p` pertenece al conjunto de procesos. |
| `\A`, `\E` | Para todo, existe al menos uno. | `\E p \in Proc : Entrar(p)` permite que entre algún proceso habilitado. |
| `{p \in S : P(p)}` | Subconjunto formado por los elementos que cumplen el predicado. | `{p \in Proc : pc[p] = "usar"}` reúne a quienes usan la impresora. |
| `[p \in S \|-> e]` | Función que asigna a cada `p` de `S` el valor de `e`. | `[p \in Proc \|-> "fuera"]` coloca a todos los participantes fuera. |
| `[S -> T]` | Conjunto de funciones de `S` en `T`. | `pc \in [Proc -> Fases]` comprueba el dominio de `pc` y sus valores permitidos. |
| `[f EXCEPT ![p] = e]` | Función igual a `f`, con un nuevo valor en `p`. | `pc' = [pc EXCEPT ![p] = "usar"]` cambia solo la posición de `p`. |
| `<<a, b>>` | Tupla ordenada. | `vars == <<pc, cola>>` agrupa dos variables para observar si alguna cambia. |
| `Append(s, e)`, `Head(s)`, `Tail(s)` | Operadores del módulo `Sequences` para añadir al final, consultar el primer elemento y obtener el resto. | En una cola FIFO no vacía, recibir un mensaje puede dejar `cola' = Tail(cola)`. |

La sintaxis y la semántica de los operadores se desarrollan en [Lamport, *Specifying Systems*, capítulos 2, 6 y 15–18](https://lamport.azurewebsites.net/tla/book.html).

## Propiedades temporales y equidad

| Término o fórmula | Significado para la verificación |
| --- | --- |
| **Seguridad (*safety*)** | Toda infracción tiene un prefijo finito que la demuestra. Una vez que dos procesos entraron juntos, ningún paso posterior puede borrar esa infracción del historial. |
| **Invariante (*invariant*)** | Predicado que se cumple en todos los estados alcanzables. Si `Mutex` expresa que hay a lo sumo un usuario, exigir que sea invariante equivale a exigir `[]Mutex`. |
| **Invariante de tipo (`TypeOK`)** | Predicado que comprueba que los valores se mantienen en los dominios previstos. Todos los procesos podrían estar en una fase válida y aun así dos de ellos estar imprimiendo. |
| **Invariante inductivo (*inductive invariant*)** | Predicado que vale inicialmente y se conserva en cada paso permitido desde cualquier estado que lo satisfaga. Sirve para demostrar seguridad. Un invariante puede necesitar hipótesis adicionales para que su prueba por inducción cierre. |
| **Vivacidad (*liveness*)** | Requisito sobre el progreso futuro, como que toda solicitud pendiente termine atendiéndose. Una espera finita, por larga que sea, todavía permite una respuesta posterior. |
| **Siempre (`[]P`)** | Para un predicado de estado `P`, exige que `P` se cumpla en el estado actual y en todos los posteriores. |
| **En algún momento (`<>P`)** | Exige que `P` se cumpla ahora o en algún estado posterior. Por sí solo, el operador no fija un plazo máximo. |
| **Respuesta o «conduce a» (`P ~> Q`)** | Equivale a `[](P => <>Q)`. Cada vez que vale `P`, debe valer `Q` en ese punto o más adelante. Para exigir atención individual, la solicitud y la respuesta deben referirse al mismo proceso o identificador. |
| **Recurrencia (`[]<>P`)** | Desde cualquier punto se vuelve a encontrar un estado donde vale `P`. En un comportamiento infinito, `P` ocurre infinitas veces. |
| **Estabilización (`<>[]P`)** | Se alcanza un punto a partir del cual `P` permanece verdadero. Por ejemplo, tras una elección, dos réplicas acaban coincidiendo en el líder y mantienen ese acuerdo. |
| **Terminación (*termination*)** | Propiedad de vivacidad que exige alcanzar un estado final, por ejemplo `<>(\A p \in Proc : pc[p] = "Done")`. Se distingue de exigir que, *si* el algoritmo termina, entregue el valor correcto. |
| **Equidad (*fairness*)** | Hipótesis que descarta ciertas ejecuciones en las que una acción se posterga indefinidamente. Debe corresponder a una garantía del sistema o de su entorno. |
| **Equidad débil (`WF_v(A)`)** | Si desde algún punto el paso `<<A>>_v` permanece habilitado continuamente, no puede quedar postergado para siempre. Si la impresora queda libre de manera permanente y Ana sigue solicitándola, la adquisición por Ana acaba ocurriendo bajo esta hipótesis. |
| **Equidad fuerte (`SF_v(A)`)** | Si `<<A>>_v` está habilitado infinitas veces, debe ocurrir infinitas veces. Abarca el caso en que la impresora queda libre repetidamente solo por intervalos breves. |
| **Ausencia de inanición (*starvation freedom*)** | Garantía individual de progreso. Si las solicitudes se mantienen hasta su atención, puede escribirse `\A p \in Proc : (Espera(p) ~> Usa(p))`. Que siempre avance algún proceso es una garantía más débil. |
| **Satisfacción vacía (*vacuous satisfaction*)** | `Espera(p) ~> Usa(p)` se cumple si `p` nunca llega a esperar. Comprobar la alcanzabilidad de la espera ayuda a interpretar un resultado favorable. |

La diferencia entre una infracción finita, una espera infinita y las dos condiciones de equidad se desarrolla en [Lamport, *Liveness*](https://lamport.azurewebsites.net/tla/tutorial/session9.html) y en el [ejemplo de equidad con recepción intermitente de mensajes](https://lamport.azurewebsites.net/tla/tutorial/session11-2.html).

## PlusCal y las herramientas de TLA+

| Término | Función |
| --- | --- |
| **PlusCal** | Lenguaje para describir algoritmos secuenciales y concurrentes con instrucciones, etiquetas y expresiones de TLA+. Su traductor genera una especificación TLA+ que TLC puede analizar. |
| **Etiqueta (*label*)** | Marca un punto de control en PlusCal. Al ejecutarse un proceso, el tramo desde una etiqueta hasta la siguiente que alcanza constituye un paso atómico. Mover una etiqueta puede cambiar los entrelazados admitidos. |
| **Contador de programa (`pc`)** | En la traducción de un algoritmo multiproceso con etiquetas, `pc[p]` registra dónde continuará el proceso `p`. También se puede definir explícitamente en un módulo escrito a mano. |
| **Identificador del proceso (`self`)** | Nombre con el que una instancia de proceso PlusCal se refiere a sí misma. Permite escribir una sola vez el algoritmo que ejecutan varios participantes. |
| **Espera condicional (`await`)** | La condición debe ser verdadera para completar el paso atómico que la contiene. Si es falsa, ese paso no puede ejecutarse y otros procesos pueden avanzar. |
| **TLC** | Verificador de modelos de estados explícitos para un subconjunto de TLA+. A partir de una especificación y su configuración genera estados concretos, comprueba propiedades y puede producir un contraejemplo. |
| **TLA+ Toolbox** | Entorno gráfico que permite editar especificaciones, configurar modelos, ejecutar TLC e inspeccionar sus trazas. |
| **TLAPS (*TLA+ Proof System*)** | Sistema para comprobar demostraciones escritas en TLA+. Permite justificar un resultado bajo hipótesis simbólicas, por ejemplo, un invariante para un conjunto arbitrario de procesos. |

Para consultar los límites de los pasos en PlusCal y el papel de cada herramienta, véanse el [manual de PlusCal, secciones 2.6 y 5.10](https://lamport.azurewebsites.net/tla/c-manual.pdf), la [guía de ejecución de TLC](https://tla.msr-inria.inria.fr/tlatoolbox/doc/model/executing-tlc.html) y la [documentación de TLAPS](https://tla.msr-inria.inria.fr/tlatoolbox/doc/prover/prover.html).

## Exploración y diagnóstico con TLC

### Cómo se configura la comprobación

- **Archivo de configuración (`.cfg`).** Selecciona qué especificación analizar, cómo instanciar sus constantes y qué comprobar. `SPECIFICATION Spec` elige los comportamientos, `INVARIANT Mutex` pide revisar un predicado en cada estado y `PROPERTY Progreso` pide comprobar una propiedad temporal.
- **Valor de modelo (*model value*).** Símbolo que representa una identidad abstracta, por ejemplo `p1`. Sirve para distinguir participantes sin atribuirles operaciones aritméticas ajenas al diseño.
- **Restricción de estado (*state constraint*).** Predicado que limita la exploración. Por ejemplo, `Len(cola) <= 3` impide seguir expandiendo estados que exceden esa cota. Declararlo como restricción recorta la búsqueda. Declararlo como invariante pide detectar si la cola puede excederla.
- **Restricción de acción (*action constraint*).** Condición sobre un estado y su sucesor que limita las transiciones exploradas. Una ruta descartada podría haber conducido a una infracción.
- **Reducción por simetría (*symmetry reduction*).** Aprovecha que intercambiar identidades produce casos equivalentes. Para usarla deben conservarse tanto la especificación como las propiedades comprobadas bajo esas permutaciones. La guía de TLC indica desactivarla al verificar vivacidad.

Para configurar una instancia y delimitar la exploración, véanse la [referencia del archivo de configuración](https://docs.tlapl.us/using:tlc:config_file), la [guía de restricciones](https://tla.msr-inria.inria.fr/tlatoolbox/doc/model/spec-options-page.html) y la [guía de valores de modelo y simetría](https://tla.msr-inria.inria.fr/tlatoolbox/doc/model/model-values.html).

### Cómo se exploran los estados

- **Estado alcanzable (*reachable state*).** Estado inicial o estado al que llega una sucesión finita de transiciones permitidas desde uno inicial. Una combinación de valores puede tener el tipo correcto y ser inalcanzable por el protocolo.
- **Grafo de estados (*state graph*).** Representación con un nodo por estado y una arista por transición. Dos órdenes distintos de acciones pueden conducir al mismo nodo.
- **Espacio de estados (*state space*).** Conjunto de configuraciones del sistema. Para comprobar un modelo desde `Init` interesa su parte alcanzable.
- **Explosión del espacio de estados (*state-space explosion*).** Crecimiento que vuelve costosa la exploración. Si cada uno de `n` procesos puede estar en tres fases, ya existen hasta `3^n` combinaciones de fases antes de considerar otros datos o descartar combinaciones inalcanzables.
- **Exploración exhaustiva (*exhaustive model checking*).** Intenta recorrer todo el grafo alcanzable del modelo configurado. Un grafo finito puede representar infinitos comportamientos gracias a sus ciclos.
- **Búsqueda en anchura (*breadth-first search*, BFS).** Estrategia predeterminada que recorre el grafo por niveles desde los estados iniciales. Con la exploración ordinaria permite encontrar una ruta de longitud mínima hasta un estado que viola un invariante.
- **Simulación (*simulation*).** Modo en que TLC genera ejecuciones eligiendo sucesores de manera pseudoaleatoria. Encontrar una infracción aporta un contraejemplo. Terminar varias muestras sin infracciones deja abiertas las rutas sin visitar.
- **Huella digital (*fingerprint*).** Resumen de 64 bits que TLC utiliza para reconocer estados visitados. Una colisión entre estados distintos puede hacer que se omita parte del grafo.

La guía de TLC detalla los [modos de búsqueda, simulación y uso de huellas](https://tla.msr-inria.inria.fr/tlatoolbox/doc/model/tlc-options-page.html).

### Cómo se lee un resultado

- **Contraejemplo (*counterexample*).** Comportamiento permitido que infringe una propiedad. Para refutar un invariante basta una ruta desde un estado inicial hasta uno donde el predicado sea falso.
- **Traza de error (*error trace*).** Secuencia que muestra los estados y las acciones relevantes para el diagnóstico. Comparar dos filas consecutivas permite identificar qué cambió y qué proceso ejecutó el paso.
- **Traza con ciclo (*lasso*).** Representación finita de un comportamiento infinito mediante un prefijo y un ciclo que se repite. En una violación de vivacidad, el ciclo puede mostrar que un proceso espera eternamente. El caso más sencillo repite un único estado.
- **Detección global de bloqueo (*deadlock checking*).** TLC informa de bloqueo al alcanzar un estado sin sucesor según `Next`. El tartamudeo implícito de `[][Next]_vars` no basta para evitar ese informe. En un algoritmo que termina por diseño conviene distinguir su estado final de un atasco prematuro.
- **Estados generados y estados distintos (*states generated*, *distinct states*).** El primer recuento incluye estados obtenidos varias veces por rutas distintas. El segundo cuenta los que TLC distingue como únicos.
- **Cola de exploración (*queue*).** Contiene los estados descubiertos pendientes de expandir. En BFS, vaciar la cola al completar la búsqueda significa que ya se procesaron los estados pendientes.
- **Cobertura de acciones (*action coverage*).** Estadística que indica qué acciones generaron sucesores y con qué frecuencia durante la exploración. Una acción de entrada que nunca genera estados puede indicar una guarda demasiado restrictiva.
- **Resultado sin errores (*no error found*).** Se interpreta junto con el modo, los parámetros, las restricciones, las propiedades activadas y si la ejecución terminó. Un resultado para dos procesos sustenta una conclusión sobre esa instancia. Extenderla a cualquier cantidad de procesos requiere un argumento adicional.

Para interpretar los mensajes y los contadores, véanse la [descripción de las trazas](https://tla.msr-inria.inria.fr/tlatoolbox/doc/model/executing-tlc.html), la [página de resultados](https://tla.msr-inria.inria.fr/tlatoolbox/branches/master/doc/model/results-page.html) y la [configuración de invariantes, propiedades y bloqueo](https://tla.msr-inria.inria.fr/tlatoolbox/doc/model/overview-page.html).

## Caso de estudio de exclusión mutua

Ana y Luis comparten una impresora. Cada proceso consulta si está libre y, si lo está, pasa a la fase `"listo"`. En un paso posterior empieza a imprimir sin volver a consultar. La exclusión mutua exige que **como máximo un proceso** esté en la fase `"usar"` en cada estado alcanzable.

### Módulo TLA+ del ejemplo

```tla
---- MODULE Impresora ----
EXTENDS Naturals, FiniteSets
CONSTANT Proc
VARIABLE pc

Init == pc = [p \in Proc |-> "fuera"]
Usuarios == {p \in Proc : pc[p] = "usar"}

Consultar(p) ==
    /\ pc[p] = "fuera"
    /\ Usuarios = {}
    /\ pc' = [pc EXCEPT ![p] = "listo"]

Entrar(p) ==
    /\ pc[p] = "listo"
    /\ pc' = [pc EXCEPT ![p] = "usar"]

Salir(p) ==
    /\ pc[p] = "usar"
    /\ pc' = [pc EXCEPT ![p] = "fuera"]

Next == \E p \in Proc : Consultar(p) \/ Entrar(p) \/ Salir(p)
Spec == Init /\ [][Next]_pc

TypeOK == pc \in [Proc -> {"fuera", "listo", "usar"}]
Mutex == Cardinality(Usuarios) <= 1
====
```

Para reproducir el caso, el módulo se guarda como `Impresora.tla`. Esta configuración de `Impresora.cfg` fija dos procesos y pide revisar dos invariantes.

```text
SPECIFICATION Spec
CONSTANT Proc = {"Ana", "Luis"}
INVARIANT TypeOK
INVARIANT Mutex
```

### Un contraejemplo, paso a paso

| Estado | Paso que produjo el estado | `pc["Ana"]` | `pc["Luis"]` | ¿Se cumple `Mutex`? |
| --- | --- | --- | --- | --- |
| 1 | Inicialización | fuera | fuera | Sí |
| 2 | Ana consulta y encuentra la impresora libre | listo | fuera | Sí |
| 3 | Luis consulta y también la encuentra libre | listo | listo | Sí |
| 4 | Ana empieza a imprimir | usar | listo | Sí |
| 5 | Luis empieza a imprimir | usar | usar | **No** |

El **estado 3** explica la carrera. Ambos procesos tienen permiso local para entrar, aunque ninguno ha reservado la impresora. El **estado 5** refuta `Mutex` porque el conjunto `Usuarios` tiene dos elementos. `TypeOK` sigue siendo verdadero porque `"usar"` es una fase válida para ambos. El orden inverso de Ana y Luis produce otra traza con la misma infracción.

Para corregir el protocolo en este nivel de abstracción, se puede añadir la guarda `/\ Usuarios = {}` a `Entrar(p)`. Así, comprobar la disponibilidad y marcar `"usar"` sucede en una sola acción. Tras entrar Ana, Luis queda en `"listo"` hasta que la impresora vuelva a quedar libre. La implementación tendría que ofrecer esa atomicidad, por ejemplo mediante un cerrojo.

¿Recibirá Luis su turno alguna vez? Esa es otra propiedad: `pc["Luis"] = "listo" ~> pc["Luis"] = "usar"`. Si Ana libera y vuelve a adquirir el recurso repetidamente, la entrada de Luis puede habilitarse solo por intervalos. Para garantizarle servicio hay que justificar una política de turnos o una hipótesis de equidad apropiada. La diferencia entre **quién puede entrar ahora** y **quién acabará entrando** separa la exclusión mutua de la ausencia de inanición.
