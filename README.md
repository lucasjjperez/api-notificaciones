# API de Notificaciones

API REST para gestionar notificaciones de usuarios autenticados y enviarlas por distintos canales (Email, SMS y Push).

## Tecnologías

- Python, FastAPI, SQLAlchemy, Alembic
- PostgreSQL
- JWT para la autenticación

## Instalación

1. Clonar el repositorio:
   ```
   git clone https://github.com/lucasjjperez/api-notificaciones.git
   cd api-notificaciones
   ```
2. Crear y activar el entorno virtual (Windows):
   ```
   python -m venv .venv
   .venv\Scripts\activate
   ```
3. Instalar las dependencias:
   ```
   pip install -r requirements.txt
   ```
4. Crear la base de datos `backend_practica` en PostgreSQL.
5. Copiar `.env.example` a `.env` y completar los valores:
   ```
   copy .env.example .env
   ```
   Para generar la `SECRET_KEY`:
   ```
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

## Ejecución

1. Iniciar el servidor (la primera vez crea las tablas):
   ```
   python -m uvicorn main:app --reload
   ```
2. Solo la primera vez, en otra terminal, marcar las migraciones como aplicadas:
   ```
   alembic stamp head
   ```
3. Abrir la documentación interactiva en `http://127.0.0.1:8000/docs`.

Flujo de uso: crear un usuario con `POST /usuarios`, autenticarse con el botón **Authorize** y crear notificaciones en `POST /usuarios/{usuario_id}/notificaciones` con canal `email`, `sms` o `push`.

## Decisiones técnicas

- **FastAPI y SQLAlchemy:** FastAPI por su validación automática con Pydantic y su documentación interactiva; SQLAlchemy como ORM para trabajar con PostgreSQL.
- **Alembic:** las migraciones llevan el historial de cambios de la base de datos.
- **Autenticación con JWT:** el login devuelve un token que identifica al usuario y los endpoints lo exigen.
- **Contraseñas con hash:** nunca se guardan en texto plano.
- **Autorización:** cada usuario solo puede ver, crear, modificar y borrar sus propias notificaciones (error 403 si intenta tocar las de otro).
- **Canales con Strategy Pattern:** cada canal (Email, SMS, Push) es una clase con `validar` y `enviar`, y un diccionario elige cuál usar. Agregar un canal nuevo es crear una clase y sumar una línea, sin tocar el código existente.
- **Validar antes de guardar:** si el envío no es válido (SMS de más de 160 caracteres, teléfono o token inválido), la API devuelve un 400 y no guarda nada.
- **Registro de envíos:** la tabla `envios` guarda el canal, el estado y la fecha de cada envío.
- **Secretos en `.env`:** la clave secreta y la dirección de la base no están en el código.
- **Envío simulado:** los canales imprimen en consola en vez de conectarse a un servicio externo.