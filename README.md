# LexFlow · Gestión de despachos jurídicos

[Acceder a la demo](https://lexflow.joseantoniocgonzalez.org/login) · [Manual con capturas](docs/manual-usuario.md) · [Pruebas y verificación](docs/testing.md)

LexFlow reúne clientes, expedientes y documentos en un mismo espacio de trabajo. El panel muestra qué asuntos vencen esta semana y cuáles requieren atención urgente. Desde un expediente se puede buscar un dato en sus documentos, abrir la página que lo contiene y anotar el siguiente paso como tarea.

**Acceso privado.** Las credenciales se facilitan por separado. La demostración utiliza datos ficticios. Todas las cuentas comparten los registros del despacho. Esta guía describe la versión de la rama de entrega.

## Recorrido de evaluación

1. En **Clientes**, busca `marquez`. Abre la ficha de Alejandro Márquez Romero y pulsa **Ver expedientes**.
2. En **EXP-2026-0001**, localiza el informe de seguimiento en **Ver documentos**. El PDF recoge la documentación pendiente de una reclamación de 12.500 €.
3. Vuelve al expediente y pulsa **Consultar con el asistente**. Pregunta **¿Cuál es el importe reclamado y por qué motivo?** y contrasta el importe con la página enlazada. Busca `justificantes` para revisar qué falta.
4. Pulsa **Preparar tarea desde las notas**. Revisa el título y la fecha antes de guardarla. Márcala como completada y localízala con el filtro **Completadas**.

![Resumen de una reclamación con el importe y el enlace a la página de origen](docs/images/resumen.png)

## Cómo está construido

La aplicación usa Python, Flask y plantillas Jinja con Bootstrap. Una fábrica inicializa la base de datos, la sesión, la protección CSRF y los módulos funcionales. PostgreSQL conserva los registros y las relaciones. Los archivos se guardan fuera de la carpeta pública y se sirven mediante rutas con sesión iniciada.

| Ruta | Responsabilidad |
| --- | --- |
| [app/auth](app/auth) y [app/cli.py](app/cli.py) | Inicio y cierre de sesión con Flask-Login y creación de cuentas desde la consola |
| [app/models.py](app/models.py) y [migrations](migrations) | Modelos SQLAlchemy y migraciones con Flask-Migrate y Alembic |
| [app/clients](app/clients) y [app/cases](app/cases) | Fichas, formularios Flask-WTF, búsquedas, estado y vencimientos |
| [app/documents](app/documents) | Validación de archivos, almacenamiento, vista previa y descarga |
| [app/dashboard](app/dashboard) y [app/tasks](app/tasks) | Consultas del panel y seguimiento de tareas por expediente |
| [app/ai](app/ai) | Extracción de texto, selección de fragmentos y enlaces a las fuentes |
| [app/templates](app/templates) y [app/static](app/static) | Interfaz y estilos adaptados a escritorio y móvil |
| [tests](tests) | Pruebas automáticas con datos temporales |

El despliegue de la demo utiliza Debian 12, PostgreSQL 15, Gunicorn gestionado por systemd y Nginx con HTTPS. El punto de entrada es `wsgi:app`. El repositorio excluye las credenciales, las copias de la base de datos y los documentos subidos.

## Uso de IA

**Durante el desarrollo.** ChatGPT y Codex ayudaron a organizar la prueba, generar y revisar código, interpretar errores de Flask y las migraciones, preparar datos ficticios, diseñar pruebas y redactar la documentación. Las comprobaciones incluyeron el uso de la aplicación en el navegador y la revisión de capturas, además de las pruebas automáticas.

**Dentro del producto.** El asistente utiliza procesamiento de lenguaje natural local. Divide el texto en fragmentos, pondera términos con TF-IDF y ordena los resultados por similitud del coseno. Reduce la repetición entre resultados. El resumen combina el estado, la prioridad y el vencimiento de la ficha con importes en euros identificados mediante expresiones explícitas de reclamación. Si aparecen importes distintos, señala la discrepancia y permite revisar las fuentes. Cada resultado identifica su fuente y, en un PDF, la página.

Este enfoque permite comprobar el texto original sin enviar expedientes a un proveedor de IA. La búsqueda depende de las palabras presentes en las fuentes. Carece de OCR y de generación de respuestas jurídicas. Los [límites de lectura](docs/manual-usuario.md#asistente) acotan el trabajo por consulta.

## Instalación local

Se necesita Python 3.11 con `venv`, una base de datos PostgreSQL vacía dedicada al proyecto y un usuario con permisos para crear tablas en ella. Desde la raíz de una copia nueva del repositorio en Linux, ejecuta el siguiente bloque.

```bash
clear
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp -n .env.example .env
mkdir -p storage/uploads
```

Configura `DATABASE_URL` en `.env` con los datos de la base local. Usa el formato `postgresql+psycopg://usuario:clave@host:puerto/base` y codifica los caracteres reservados de la contraseña para una URL. Para generar la clave de sesión solo si el campo está vacío, ejecuta lo siguiente.

```bash
clear
.venv/bin/python - <<'PY'
from pathlib import Path
from secrets import token_hex

path = Path(".env")
path.chmod(0o600)
lines = path.read_text().splitlines()
if "SECRET_KEY=" in lines:
    lines[lines.index("SECRET_KEY=")] = "SECRET_KEY=" + token_hex(32)
    path.write_text("\n".join(lines) + "\n")
PY
```

Aplica las migraciones, crea tu primera cuenta y arranca el servidor de desarrollo. Introduce el nombre, el correo y una contraseña de al menos 12 caracteres cuando se soliciten.

```bash
clear
.venv/bin/python -m flask --app wsgi db upgrade
.venv/bin/python -m flask --app wsgi crear-usuario
.venv/bin/python -m flask --app wsgi run --host 127.0.0.1
```

Abre [LexFlow en local](http://127.0.0.1:5000/login). La instalación empieza vacía. Para reproducir el recorrido puedes crear un cliente y un expediente y adjuntar el TXT descrito en la [guía de pruebas](docs/testing.md). La interfaz carga Bootstrap desde jsDelivr.

## Posibles mejoras

- Definir permisos por profesional y registrar el historial de cambios de cada expediente.
- Incorporar recordatorios configurables y una vista de calendario.
- Ampliar la búsqueda a documentos escaneados mediante OCR y medir la calidad de los resultados con consultas de referencia.

Proyecto de demostración para el proceso de selección de Derecho Virtual.
