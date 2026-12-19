from database import SessionLocal
from models import EnvioNotificacion

db = SessionLocal()

try:
    envios = db.query(EnvioNotificacion).all()

    for envio in envios:
        print(envio.id, envio.notificacion_id, envio.canal, envio.estado, envio.fecha)

    if not envios:
        print("No hay envíos registrados")

finally:
    db.close()