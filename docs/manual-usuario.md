# Manual de usuario de LexFlow

[Volver al proyecto](../README.md) · [Abrir LexFlow](https://lexflow.joseantoniocgonzalez.org/login)

Esta guía sigue una reclamación de cantidad desde la ficha del cliente hasta la revisión de sus justificantes de pago. Si quieres explorar la demo sin modificar datos, puedes llegar hasta la consulta del informe y salir sin guardar la tarea.

[Inicio](#inicio) · [Clientes](#clientes) · [Expedientes](#expedientes) · [Documentos](#documentos) · [Asistente](#asistente) · [Tareas](#tareas)

## Inicio

Introduce el correo y la contraseña de tu cuenta y pulsa **Iniciar sesión**. En el móvil, abre **Menú** para cambiar de sección. Al terminar, usa **Cerrar sesión**. Las cuentas acceden al mismo despacho. Utiliza datos ficticios en la demo.

El panel permite organizar el día. **Próximos vencimientos** muestra los expedientes abiertos o en trámite que vencen hoy o en los seis días siguientes. Si la semana está libre, aparecen hasta cinco fechas posteriores, separadas del recuento semanal. **Asuntos urgentes** reúne los expedientes activos marcados con prioridad urgente. Puedes abrirlos pulsando el asunto.

Pulsa **Tareas vencidas** para ver todas las tareas pendientes cuya fecha límite ya pasó. El contador aparece en rojo si hay retrasos. Las tareas de hoy empiezan a contar como vencidas mañana si siguen pendientes. El total incluye las que no caben en la lista de cinco tareas de Inicio.

![Panel con cuatro próximos vencimientos y dos asuntos urgentes](images/panel.webp)

*Las capturas proceden de distintas fases de la demostración. Las cifras y fechas cambian con la actividad del despacho. La versión con tareas también muestra hasta cinco tareas pendientes en Inicio.*

## Clientes

En **Clientes**, escribe `marquez` y pulsa **Buscar**. Encontrarás a Alejandro Márquez Romero aunque omitas la tilde. También puedes buscar por documento identificativo, correo o teléfono. Si no encuentras una ficha, comprueba el filtro de clientes activos e inactivos.

Abre la ficha pulsando el nombre o **Ver**. Desde aquí puedes editar los datos de contacto y acceder a todos los asuntos y archivos del cliente.

![Ficha de Alejandro antes de abrir su primer expediente, con accesos a documentos y expedientes](images/cliente.webp)

### Dar de alta un cliente

1. Pulsa **+ Nuevo cliente**. Selecciona el tipo de cliente e introduce su nombre completo o razón social.
2. Añade los datos de contacto, dirección y observaciones que procedan. Mantén activado **Cliente activo** si vas a abrir un expediente.
3. Pulsa **Crear cliente**. Si aparece un aviso de documento duplicado, busca el DNI, NIE o NIF para comprobar si la ficha ya existe.

<details>
<summary>Ver qué ocurre si falta el nombre</summary>

![Campo obligatorio resaltado y aviso El nombre es obligatorio](images/validacion.webp)

Corrige el campo señalado y vuelve a enviar el formulario.

</details>

## Expedientes

Pulsa **Ver expedientes** en la ficha de Alejandro y abre **EXP-2026-0001**. También puedes buscar la referencia en **Expedientes**. La ficha reúne la descripción, los datos judiciales, las notas internas, el cliente y las fechas. En el ejemplo, la reclamación tiene prioridad alta y está en trámite.

![Expediente de reclamación con acceso al asistente, documentos y tareas](images/expediente.png)

### Abrir o actualizar un asunto

- Para abrirlo, pulsa **+ Nuevo expediente** desde la ficha de un cliente activo. Comprueba el cliente, escribe el asunto y elige área jurídica, estado, prioridad y fecha de apertura. Completa los demás datos disponibles y pulsa **Crear expediente**.
- Para cambiar la prioridad o el próximo vencimiento, pulsa **Editar expediente** y después **Guardar cambios**. La fecha de cierre y el vencimiento deben ser iguales o posteriores a la apertura.

El **estado** indica en qué fase está el asunto. La **prioridad** indica la atención que requiere. Un expediente puede estar en trámite y ser urgente al mismo tiempo.

## Documentos

El lugar desde el que abres **Ver documentos** determina qué archivos ves.

| Desde dónde accedes | Qué aparece |
| --- | --- |
| Ficha del expediente | Archivos vinculados a ese asunto |
| Ficha del cliente | Archivos generales del cliente y los de sus expedientes |
| Menú Documentos | Listado del despacho, con búsqueda por nombre o descripción y filtro por categoría |

Para localizar contratos, elige **Contrato** y pulsa **Buscar**. Si aparece una franja que limita la consulta a un cliente o expediente, pulsa **Ver todos** para ampliar el listado.

![Listado filtrado por la categoría Contrato](images/contratos.webp)

### Adjuntar y comprobar un archivo

1. Desde el expediente, pulsa **+ Subir documento**. Selecciona el archivo y confirma que el destino muestra la referencia correcta. Usa la ficha del cliente como destino si el archivo es común a varios asuntos.
2. Selecciona una categoría, añade una descripción si te resulta útil y pulsa **Subir documento**.
3. Pulsa **Ver** para consultar un PDF, una imagen JPG o PNG o un TXT. Usa **Descargar** para conservar una copia o abrir un DOCX o XLSX.

La aplicación admite una petición de hasta 16 MiB, incluidos los datos del formulario. Si un archivo está cerca del límite, reduce su tamaño.

En **EXP-2026-0001**, abre `Informe_EXP-2026-0001.pdf`. El apartado **Documentación pendiente** identifica los justificantes que faltan.

<details>
<summary>Ver el informe de seguimiento de la demo</summary>

![Informe con importe, datos del procedimiento, documentación pendiente y próximo vencimiento](images/pdf.webp)

</details>

## Asistente

Desde el expediente, pulsa **Consultar con el asistente**. Pulsa **Ver resumen** o deja el campo vacío y pulsa **Analizar expediente**. También puedes preguntar **¿Cuál es el importe reclamado y por qué motivo?**

![Resumen de la reclamación de 12.500 € con un enlace al informe](images/resumen.png)

En este ejemplo, el importe enlaza a la primera página del informe. El motivo se extrae del asunto y la ficha aporta el estado, la prioridad y el vencimiento. Si aparecen varias cantidades reclamadas diferentes, se muestran hasta cuatro con su fuente para que puedas contrastarlas. Si el asistente no reconoce un importe reclamado en euros, consulta los originales.

Para localizar un dato concreto, escribe **¿Qué justificantes faltan?** y pulsa **Analizar expediente**.

![Consulta sobre justificantes con resultados del informe y las observaciones internas](images/asistente.png)

Abre el enlace **Página 1** del informe. En este asunto, el documento menciona la documentación bancaria y los justificantes de pago del cliente. Comprueba el contexto en el original antes de decidir qué solicitar.

**Añadir una nota.** En **Fuentes de la consulta**, pulsa **Añadir observaciones internas** o **Editar observaciones internas**. El enlace abre el campo de la ficha. Para conservar anotaciones anteriores, añade el texto en una línea nueva y pulsa **Guardar cambios**. Este campo es compartido por el despacho. Las notas de una tarea se editan por separado.

**Alcance de la consulta.** El asistente selecciona hasta cuatro fragmentos del asunto, la descripción, las observaciones y los cinco PDF o TXT más recientes asociados directamente al expediente. Los documentos generales del cliente y los de otros asuntos quedan fuera de la consulta.

- El análisis admite hasta 8 MiB por archivo. Lee las primeras 12 páginas de un PDF, hasta 5.000 caracteres por página, o los primeros 60.000 caracteres de un TXT. Limita la selección a 80 fragmentos por página o bloque de texto.
- Si un PDF solo contiene imágenes, consulta el original. El asistente necesita texto legible. Si la búsqueda queda vacía, prueba con una palabra literal como `justificantes`.
- El análisis se realiza en el servidor de LexFlow. La herramienta selecciona pasajes por relevancia y puede omitir información. La consulta por sí sola deja intacto el expediente.

## Tareas

Para recordar la solicitud de justificantes, pulsa **Preparar tarea desde las notas** en el asistente. El formulario copia hasta 200 caracteres de las observaciones internas como título provisional. Si el asunto carece de notas, verás **Nueva tarea**. También puedes empezar desde **+ Nueva tarea** en la ficha del expediente.

![Formulario con el expediente seleccionado y la solicitud de justificantes como tarea](images/nueva-tarea.png)

1. Revisa el expediente y concreta la acción, por ejemplo, **Solicitar los justificantes de pago del cliente**.
2. Ajusta la prioridad y la fecha límite. Al empezar desde la ficha se proponen las del expediente, si están disponibles. Puedes fijar una fecha anterior para tener margen.
3. Añade notas si procede y pulsa **Guardar tarea**. Comprueba que aparece en **Tareas** y en la ficha del expediente.

![Listado de tareas con la acción para completar la solicitud y el acceso al expediente](images/tareas.png)

**Pendientes** incluye las tareas que todavía están abiertas. Usa **Para hoy** o **Vencidas** para atender primero las más próximas o atrasadas. Puedes buscar por título, asunto o cliente. Si estás viendo un único expediente, pulsa **Todos los expedientes** para ampliar la consulta.

Cuando recibas los justificantes, pulsa **Completar**. Para recuperar una tarea, elige **Completadas**, pulsa **Buscar** y después **Reabrir**. Cambiar la fecha o completar una tarea mantiene el vencimiento y el estado del expediente. Para modificarlos, utiliza **Editar expediente**.

Si un expediente no aparece al crear una tarea, comprueba su estado. Las tareas nuevas se pueden vincular a expedientes abiertos, en trámite o suspendidos.

[Volver al inicio del manual](#inicio) · [Ver las pruebas](testing.md)
