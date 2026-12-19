from database import SessionLocal
from models import Usuario

db = SessionLocal()

try:
    usuario = db.query(Usuario).filter(Usuario.id == 17).first()

    if usuario:
        print(usuario.id, usuario.nombre, usuario.edad)
    else:
        print("Usuario no encontrado")

finally:
    db.close()