# Verificación de LexFlow

[Proyecto](../README.md) · [Manual de usuario](manual-usuario.md)

## Pruebas automáticas

Desde la raíz del proyecto con las dependencias instaladas, ejecuta el siguiente bloque.

```bash
clear
.venv/bin/python -m unittest discover -s tests -v
```

La [batería de pruebas](../tests/test_lexflow.py) crea una base SQLite en memoria y una carpeta temporal para los archivos de cada prueba. Genera un PDF de dos páginas para comprobar que la referencia apunta a la página correcta. Los quince casos pasaron en el entorno de revisión.

| Área | Comprobación |
| --- | --- |
| Cuenta | Contraseña oculta, longitud mínima, correo normalizado y rechazo de duplicados |
| Sesión | Protección CSRF y redirección al cerrar sesión |
| Ciclo de una tarea | Crear, editar, completar, reabrir y conservar el vencimiento del asunto |
| Alta de tareas | Precarga de notas y rechazo de títulos vacíos, expedientes inexistentes o cerrados |
| Filtros | Separación de tareas vencidas, de hoy y futuras por expediente |
| Panel | Último día de la semana, fechas posteriores, vencidos y exclusión de archivados |
| Tareas vencidas | Contador completo, enlace al filtro, exclusión de hoy y actualización tras completar o reabrir |
| PDF | Consulta, referencia a la página 2 y descarga |
| Alcance documental | Separación de expedientes de un mismo cliente, texto HTML escapado y archivo ausente |
| Formato | Rechazo de un archivo inválido con extensión PDF |
| Búsqueda | Tildes, consulta sin coincidencias y reducción de duplicados |
| Resumen | Consulta por importe, campo en blanco y botón de resumen con datos de la ficha |
| Cifras ajenas | Exclusión de facturas abonadas y de importes de otro expediente |
| Importes distintos | Aviso, valores originales y referencias a las páginas correspondientes |
| Texto del PDF | Separación de encabezados, apartados y vencimientos |

WTForms avisa de que en la versión 3.4 cambiará la forma de declarar las opciones de selección. Conviene revisar los campos `SelectField` antes de actualizar la dependencia fijada en el proyecto.

## Comprobaciones de integración realizadas en local

- **PostgreSQL 16.2 y Python 3.12.16.** Se probó la cadena de migraciones desde una base vacía y el paso de `92c9439d4fef` a `a704edb912c8`. Se comprobó la reversión en una base desechable y se volvió a aplicar la migración. El control de Alembic quedó sin diferencias de esquema pendientes.
- **Chromium, 1360 × 920.** Se creó una cuenta de prueba, se inició sesión, se creó y buscó un cliente, se abrió un expediente y se subió un PDF. La descarga coincidió byte a byte con el original. Se comprobó el resumen con dos PDF, el importe de 12.500 €, el enlace a la página 1, la consulta vacía y el acceso al campo de observaciones internas. Se guardó la tarea desde las observaciones, se completó, se reabrió y se verificó en el panel.
- **Chromium, 390 × 844.** Se comprobó la navegación por el menú y el ancho de ocho vistas. El panel, las listas de clientes, expedientes, documentos y tareas, la ficha de expediente, el asistente y el alta de tarea se ajustaron al ancho de la pantalla.

Son comprobaciones locales. El servidor de demostración utiliza Python 3.11 y PostgreSQL 15. La comprobación de la versión desplegada se realiza por separado.

## Recorrido reproducible en una instalación vacía

1. Crea una cuenta según el [README](../README.md), inicia sesión y da de alta un cliente ficticio activo.
2. Crea dos expedientes para ese cliente. En el primero escribe **Pedir justificantes de pago** en las observaciones y asigna un próximo vencimiento dentro de seis días. Comprueba que aparece en el panel.
3. Guarda como `seguimiento.txt` en UTF-8 la frase **Falta el albarán de entrega del pedido.** Sube el archivo al primer expediente y selecciona la categoría **Informe**.
4. Consulta `albaran` en el asistente del primer expediente. El fragmento debe indicar el nombre del archivo. Repite la búsqueda en el segundo expediente, donde ese archivo debe quedar fuera de las fuentes.
5. En el primer expediente pulsa **Preparar tarea desde las notas**. Comprueba el título, cambia la fecha a hoy y guarda. Confirma su presencia en **Para hoy** y comprueba que el vencimiento del expediente sigue dentro de seis días.
6. Completa la tarea, búscala en **Completadas** y vuelve a abrirla. Cierra sesión y comprueba que el acceso a la ficha solicita identificación.

## Comprobaciones al publicar

Antes de actualizar, conserva una copia recuperable de la base de datos y de los archivos subidos. Registra la revisión de código y la migración de partida. La migración de tareas añade una tabla y dos índices. Revertirla elimina esa tabla y sus tareas.

Después de actualizar, comprueba la revisión de Alembic, el acceso HTTPS y la sesión. Contrasta los recuentos con los anteriores a la actualización. Abre un PDF existente, consulta un fragmento, crea una tarea de prueba y comprueba el panel. Finaliza cerrando la sesión.
