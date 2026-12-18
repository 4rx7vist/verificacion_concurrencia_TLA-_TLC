# Taller de concurrencia con TLA+ y TLC

Una cuenta tiene $100 y dos personas solicitan retirar $80 cada una. ¿Puede el banco aprobar ambos retiros y terminar con −$60? En tres actividades vas a reconstruir ese error, corregir el modelo y comprobar que las dos solicitudes reciban una respuesta.

El taller está pensado para **45 minutos de trabajo en parejas**. Una persona modifica el modelo y otra comprueba en el grafo si el cambio hizo lo que esperaban. Intercambien roles después de la primera actividad.

## Inicio rápido

1. Descarga y descomprime el proyecto. Abre una terminal en la carpeta que contiene `compose.yaml`.
2. Inicia Docker Desktop o Docker Engine con Docker Compose v2 o posterior. En Windows usa contenedores Linux. Necesitas internet durante la primera construcción para descargar la imagen, Java, TLC y Graphviz.
3. Ejecuta la primera actividad.

```sh
docker compose run --build --rm taller 1
```

**El primer resultado esperado es una infracción de `SaldoNoNegativo`.** La última línea con una ruta indica dónde abrir `informe.html` en el navegador. Cada intento conserva su propia carpeta en `taller/evidencias/`. Los nombres empiezan con el número de actividad y la fecha y hora UTC.

Para repetir una actividad después de guardar tus cambios, usa el comando correspondiente. Docker lee directamente los archivos de `taller/modelos/` y ejecuta TLC sin red.

```sh
docker compose run --rm taller 1
docker compose run --rm taller 2
docker compose run --rm taller 3
```

Abre la [presentación](Verificacion-concurrencia-TLA-TLC.html) en tu navegador. La diapositiva 14 permite recorrer las dos rutas del modelo original y comparar el diseño corregido. La diapositiva 17 explica las cifras de TLC. También tienes un [glosario de consulta](glosario-concurrencia-tla-tlc.md).

## Actividad 1 · Reconstruir la carrera (12 min)

**Archivos** [Carrera.tla](taller/modelos/Carrera.tla) y [Carrera.cfg](taller/modelos/Carrera.cfg).

Cada solicitud puede cobrar una sola vez. Validar consulta el saldo y registra una autorización o un rechazo. Retirar descuenta el importe del saldo vigente basándose en la autorización previa. La consulta y el débito son dos pasos separados.

1. Antes de leer el resultado, anota qué saldo esperas si A termina antes de que B consulte. Compáralo con el caso en que ambos consultan primero.
2. Abre el informe de la primera ejecución. Identifica el primer estado con dos autorizaciones y el primero con saldo negativo. Registra el nombre de la acción que conecta cada estado con el anterior.
3. Sigue las flechas de `grafo.svg` hasta encontrar un final válido y un final con sobregiro. ¿Por qué hay varios nodos con $100? ¿Qué diferencia hay entre la traza y el grafo?
4. Cambia `Monto` de 80 a 50 en `Carrera.cfg`, ejecuta de nuevo la actividad 1 y explica por qué cambia el resultado aunque las acciones sean idénticas. Restaura 80.

**Para completar la actividad**

Tu tabla explica el paso de $100 a $20 y luego a −$60 con los retiros de $80. Conserva las dos ejecuciones. El grafo de TLC puede ser parcial cuando la búsqueda se detiene al hallar un error. El de la presentación ilustra también el orden inverso y omite los pasos sin cambios.

## Actividad 2 · Completar el retiro atómico (18 min)

**Archivos** [Atomico.tla](taller/modelos/Atomico.tla) y [Atomico.cfg](taller/modelos/Atomico.cfg).

1. Ejecuta la actividad 2 con la plantilla. Observa qué hace `PuedePagar == TRUE` cuando quedan $20.
2. Cambia solo el primer `TRUE`, en la definición de `PuedePagar`. Escribe una condición que compare `saldo` con `Monto`. El importe exacto también se puede retirar. Mantén las dos acciones, el débito y las comprobaciones de la configuración.
3. Vuelve a ejecutar la actividad 2 con cada importe de la tabla. Modifica `Monto` en `Atomico.cfg` y deja `Inicial = 100`. Restaura el importe de 80 al terminar.

| Monto por solicitud | Resultado esperado | Saldo final |
| --- | --- | --- |
| $80 | Un pago y un rechazo, en cualquier orden de llegada | $20 |
| $50 | Dos pagos | $0 |
| $120 | Dos rechazos | $100 |

**Para completar la actividad**

Los dos invariantes pasan en los tres casos. `SaldoNoNegativo` evita sobregiros. `SinRechazoIndebido` exige que tras un rechazo haya menos fondos que el importe solicitado. Esta segunda regla funciona aquí porque el saldo solo disminuye. Explica por qué rechazar siempre daría una falsa sensación de seguridad si solo se comprobara el primer invariante.

## Actividad 3 · Garantizar una respuesta (15 min)

**Archivos** [Atomico.tla](taller/modelos/Atomico.tla), con tu corrección anterior, y [Progreso.cfg](taller/modelos/Progreso.cfg). La actividad 3 usa su propia configuración con retiros de $80.

1. Ejecuta la actividad 3 dejando `SpecViva` como está. Busca `Temporal property Atendidas was violated` y `Stuttering`. Anota qué solicitud queda pendiente en tu traza. El orden puede variar.
2. Examina `Atendidas == <>Final`. Una respuesta puede ser un pago o un rechazo. Explica por qué un saldo válido puede repetirse indefinidamente mientras una solicitud espera.
3. Sustituye el `TRUE` de `SpecViva` por una condición de equidad débil. Usa la forma `WF_v(Accion)`, con la tupla de variables y la acción que agrupa las dos formas de resolver una solicitud. Conserva la conjunción con `Spec`.
4. Ejecuta de nuevo la actividad 3. Compara el número de estados distintos y el resultado temporal antes y después. ¿Por qué es suficiente esa hipótesis cuando solo existen dos solicitudes y cada paso de procesamiento resuelve una?

**Para completar la actividad**

TLC termina sin infracciones de seguridad ni de `Atendidas`. Identifica qué garantía tendría que ofrecer el sistema real para justificar la equidad que agregaste.

## Entrega del equipo

Crea un ZIP con las carpetas seleccionadas de `taller/evidencias/` y los PDF de análisis. Cada informe tiene campos para los nombres y las respuestas. Rellénalos y pulsa **Imprimir o guardar en PDF** antes de cerrar la pestaña. Las respuestas se guardan al imprimir. Conserva juntos el HTML y su SVG para que el grafo se vea al reabrir el informe.

| Evidencia | Qué incluir |
| --- | --- |
| Modelo inicial y corrección | Copias de los archivos `.tla` y `.cfg` de los intentos elegidos |
| Grafo de estados | `grafo.dot` y `grafo.svg` del error y de la corrección |
| Contraejemplo | `traza.md`, tabla de estados del informe y captura del error de TLC |
| Verificación exitosa | Captura de la salida de TLC y `tlc.txt` con las métricas |
| Análisis en PDF | Comparación de las rutas, pruebas con distintos montos y justificación de la equidad |

Para las capturas, despliega **Ver la salida completa de TLC** en el informe o utiliza la terminal. Una infracción prevista produce evidencia y el comando termina normalmente. Si hay errores de sintaxis o configuración, revisa `tlc.txt` y corrige los archivos de `taller/modelos/`. Los archivos dentro de las evidencias son copias del intento.

### Cómo interpretar los resultados

- **Estados generados** incluye las visitas repetidas. **Estados distintos** cuenta los estados únicos encontrados.
- **Pendientes** indica cuántos estados faltaba expandir. Una infracción puede detener la búsqueda con estados pendientes.
- **Profundidad** indica el nivel máximo explorado en la búsqueda en anchura. El estado inicial está en el nivel 1.
- **No error has been found** se refiere a las propiedades activadas para esa instancia. Comprueba que elegiste la configuración de la actividad correspondiente.

Si Docker indica que no está en ejecución, inicia el motor y verifica que `docker version` muestre el servidor. Si no encuentra el archivo Compose, vuelve a la carpeta raíz del proyecto. Con una imagen anterior, repite el comando inicial con `--build`.

El taller usa [TLA+ Tools 1.8.0](https://github.com/tlaplus/tlaplus/releases/tag/v1.8.0) y [Graphviz](https://graphviz.org/). Para revisar el fundamento de la verificación, consulta [Specifying Systems, capítulos 2, 8 y 14](https://lamport.azurewebsites.net/tla/book.html).
