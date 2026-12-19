from datetime import datetime, timezone


class CanalNotificacion:
    def validar(self, notificacion, usuario):
        pass

    def enviar(self, notificacion):
        raise NotImplementedError("Cada canal tiene que definir cómo se envía")


class CanalEmail(CanalNotificacion):
    def validar(self, notificacion, usuario):
        if usuario.email is None or "@" not in usuario.email:
            raise ValueError("El email del destinatario no es válido")

    def generar_template(self, notificacion):
        return (
            f"Asunto: {notificacion.titulo}\n"
            f"\n"
            f"Hola,\n"
            f"{notificacion.contenido}\n"
            f"\n"
            f"Saludos, el equipo de notificaciones"
        )

    def enviar(self, notificacion):
        template = self.generar_template(notificacion)
        print("Enviando email:")
        print(template)


class CanalSMS(CanalNotificacion):
    def validar(self, notificacion, usuario):
        if notificacion.telefono is None or not notificacion.telefono.isdigit():
            raise ValueError("El número de teléfono es obligatorio y solo puede tener dígitos")

        if len(notificacion.contenido) > 160:
            raise ValueError("El SMS no puede superar los 160 caracteres")

    def enviar(self, notificacion):
        fecha = datetime.now(timezone.utc)
        print(f"Enviando SMS al {notificacion.telefono} ({fecha:%Y-%m-%d %H:%M:%S}): {notificacion.titulo}")


class CanalPush(CanalNotificacion):
    def validar(self, notificacion, usuario):
        if notificacion.token_dispositivo is None or len(notificacion.token_dispositivo) < 10:
            raise ValueError("El token del dispositivo no es válido")

    def formatear_payload(self, notificacion):
        return {
            "to": notificacion.token_dispositivo,
            "title": notificacion.titulo,
            "body": notificacion.contenido,
        }

    def enviar(self, notificacion):
        payload = self.formatear_payload(notificacion)
        print(f"Enviando Push: {payload}")



CANALES = {
    "email": CanalEmail(),
    "sms": CanalSMS(),
    "push": CanalPush(),
}