# Sistema de seguimiento escolar

Prototipo web para gestionar y consultar el seguimiento de estudiantes en riesgo de deserción escolar.

Proyecto de grado UNAD — Grupo 85.

## Alcance actual

La gestión se realiza mediante el administrador de Django. El reporte de casos dispone de una pantalla propia.

Funciones implementadas:
- Registro de estudiantes y factores de riesgo.
- Registro de alertas y apertura de casos con responsable.
- Registro de acciones y compromisos.
- Programación de seguimientos y consulta de pendientes.
- Validación de avances y resultados al marcar un seguimiento como realizado.
- Cambio de estado del caso con motivo e historial.
- Consulta de registros según permisos.
- Reporte de casos con filtros y exportación CSV.
- Historial de operaciones realizadas en el administrador.

El historial del administrador identifica usuario, fecha y operación; en las modificaciones identifica los campos cambiados. Los cambios de estado del caso conservan además los estados anterior y nuevo y el motivo.

Las pruebas utilizan datos ficticios. El prototipo está configurado para ejecución local y pruebas académicas.

## Entorno utilizado

- Windows 11.
- Python 3.13.7.
- Django 5.2.19.
- PostgreSQL 17.
- Git.
- Dependencias especificadas en requirements.txt.

## Instalación en Windows

Ejecutar los comandos en PowerShell.

### 1. Obtener el código

Se necesita acceso al repositorio privado:

```powershell
git clone https://github.com/Yuri-Alejandra/seguimiento-escolar-unad.git
cd seguimiento-escolar-unad
```

### 2. Crear el entorno e instalar dependencias

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Los comandos usan directamente el Python del entorno; no requieren activar PowerShell.

### 3. Preparar PostgreSQL

Desde pgAdmin, con una cuenta administradora de PostgreSQL:

1. Crear un rol de inicio de sesión llamado seguimiento_user.
2. Asignarle una contraseña local.
3. Crear la base seguimiento_escolar con seguimiento_user como propietario.

Si ya existen, utilizar sus credenciales locales.

### 4. Configurar las variables de entorno

Crear .env a partir del ejemplo:

```powershell
Copy-Item .env.example .env
```

Editar .env con los datos locales:

```dotenv
SECRET_KEY=REEMPLAZAR_CON_UNA_CLAVE_GENERADA
DB_NAME=seguimiento_escolar
DB_USER=seguimiento_user
DB_PASSWORD=REEMPLAZAR_CON_LA_CONTRASENA_LOCAL
DB_HOST=127.0.0.1
DB_PORT=5432
```

Generar una clave con:

```powershell
.\.venv\Scripts\python.exe -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copiar la clave generada en SECRET_KEY, entre comillas simples.

El archivo .env contiene información privada y no debe subirse a GitHub. El archivo .env.example solo contiene valores de ejemplo.

### 5. Crear las tablas y la cuenta administradora

Para una base nueva:

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py check
```

Las migraciones crean las tablas, pero no cargan los datos ficticios ni el grupo Consulta.

### 6. Ejecutar el prototipo

```powershell
.\.venv\Scripts\python.exe manage.py runserver
```

Abrir:
- Administrador: http://127.0.0.1:8000/admin/
- Reporte: http://127.0.0.1:8000/reportes/casos/

Mantener abierta la terminal mientras se utiliza el sistema. Detenerlo con Ctrl + C.

## Grupo de consulta

Desde una cuenta administradora:

1. Crear el grupo Consulta.
2. Asignar únicamente los permisos de visualización de:
   - Estudiante.
   - Factor de riesgo.
   - Alerta.
   - Caso.
   - Acción.
   - Compromiso.
   - Seguimiento.
   - Cambio de estado del caso.
3. Crear un usuario activo con acceso al administrador (staff).
4. Dejar desmarcada la opción de superusuario.
5. Asignarle el grupo Consulta y dejar vacíos los permisos individuales.

El reporte requiere un usuario activo con acceso al administrador y permiso para ver casos.

Para impedir nuevos ingresos de una cuenta, desmarcar Activo y guardar.

## Flujo de demostración

1. Registrar un estudiante ficticio.
2. Crear factores de riesgo.
3. Registrar una alerta asociada al estudiante.
4. Abrir un caso desde esa alerta y asignar responsable.
5. Registrar acciones y compromisos.
6. Programar y consultar seguimientos.
7. Cambiar el estado del caso indicando el motivo.
8. Consultar los historiales.
9. Filtrar el reporte y descargar el CSV.
10. Verificar las restricciones con una cuenta de consulta.

## Respaldo y recuperación

Para generar un respaldo en pgAdmin:

1. Seleccionar la base utilizada.
2. Abrir Backup.
3. Elegir formato Custom.
4. Seleccionar una ruta y nombre con extensión .backup.
5. Ejecutar y comprobar la finalización correcta.

Para probar la recuperación:

1. Crear una base independiente y vacía.
2. Seleccionar esa base y abrir Restore.
3. Seleccionar el archivo .backup mediante el explorador.
4. Ejecutar y revisar el resultado.
5. Comparar registros y relaciones con la base original.

Se realizó una restauración de prueba en seguimiento_escolar_prueba_restore y se comprobaron el caso cerrado, las fechas y estados de los seguimientos y la existencia del grupo Consulta.

El respaldo de una base incluye los usuarios y grupos de Django. Los roles de PostgreSQL deben existir en el servidor de destino.

Los respaldos se conservan en la carpeta de entrega compartida. GitHub conserva el código y las migraciones; no sincroniza los registros de la base de datos.

## Actualizar una instalación existente

Con los cambios locales previamente revisados y guardados en Git, detener el servidor y ejecutar:

```powershell
git status
git pull --ff-only origin main
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py runserver
```

Si Git informa cambios pendientes o divergencias, resolverlos antes de continuar.

## Pruebas y evidencias

Los resultados se registran en Matriz_Pruebas_Fase4.xlsx y las capturas se conservan en la carpeta de evidencias de la entrega.

Solo se consideran aprobadas las pruebas ejecutadas que cumplen su resultado esperado. Las pruebas pendientes deben conservar ese estado.

## Configuración de ejecución

El prototipo utiliza el servidor de desarrollo de Django. DEBUG y ALLOWED_HOSTS se configuran mediante variables de entorno en el archivo .env. Para la demostración local se utiliza DEBUG=True y ALLOWED_HOSTS=127.0.0.1,localhost. El idioma predeterminado es español de Colombia. La configuración de producción requiere una revisión adicional antes de publicar el sistema.