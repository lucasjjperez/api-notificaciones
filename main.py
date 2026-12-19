
from fastapi import FastAPI, Query, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field, ConfigDict
from routers.clientes import router as clientes_router
from database import Base, engine, get_db
from models import Usuario as UsuarioDB, Notificacion as NotificacionDB, EnvioNotificacion as EnvioDB
from security import hash_password, verify_password, create_access_token, verify_access_token
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from typing import Literal
from services.usuarios import (
    buscar_usuario,
    crear_usuario,
    actualizar_usuario,
    eliminar_usuario
)
from services.canales import CANALES

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def obtener_token(token: str = Depends(oauth2_scheme)):
    payload = verify_access_token(token)
    if payload is None:
        raise HTTPException(
    status_code=401,
    detail="Token inválido o expirado"
)
    return payload


class Usuario(BaseModel):
    nombre: str = Field(min_length=3, max_length=30)
    edad: int = Field(ge=18)


class UsuarioEntrada(BaseModel):
    nombre: str
    edad: int
    telefono: str
    direccion: str
    password: str
    email: str


class UsuarioSalida(BaseModel):
    id: int
    nombre: str
    edad: int

class NotificacionSalida(BaseModel):
    id: int
    titulo: str
    contenido: str
    canal: str
    usuario_id: int

    model_config = ConfigDict(from_attributes=True)

class NotificacionEntrada(BaseModel):
    titulo: str
    contenido: str
    canal: Literal["email", "sms", "push"]
    token_dispositivo: str | None = None
    telefono: str | None = None

class LoginEntrada(BaseModel):
    email: str
    password: str


app = FastAPI(
    title="TzuyuAPI — The Backend 👑",
    description="ChouAPI 👑",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)

app.include_router(clientes_router)

usuarios = []


@app.get("/", tags=["General"])
def inicio():
    return {"mensaje": "Mi primera API funciona"}


@app.get("/usuario", tags=["Usuarios"])
def obtener_usuario():
    return {
        "id": 1,
        "nombre": "Lucas",
        "profesion": "Backend Developer"
    }


@app.get("/producto", tags=["Productos"])
def obtener_producto():
    return {
        "id": 1,
        "nombre": "Teclado mecanico",
        "precio": 45000
    }


@app.get("/pedidos", tags=["Pedidos"])
def obtener_pedidos(estado: str):
    return {
        "estado_buscado": estado,
        "mensaje": "Pedidos filtrados correctamente"
    }


@app.get("/productos", tags=["Productos"])
def obtener_productos(categoria: str = "todas"):
    return {
        "categoria_buscada": categoria,
        "mensaje": "Producto filtrados correctamente"
    }


@app.get("/productos/precio", tags=["Productos"])
def definir_precio(precio_minimo: float = Query(default=1000, ge=0)):
    return {
        "precio_minimo_buscado": precio_minimo
    }


@app.get("/usuarios/buscar", tags=["Usuarios"])
def obtener_usuarios(nombre: str = "todas", edad_minima: int = 18):
    return {
        "nombre_buscado": nombre,
        "edad_minima": edad_minima
    }


@app.get("/usuarios/nombres", tags=["Usuarios"])
def recibir_nombre(nombre: str = Query(min_length=3, max_length=20)):
    return {
        "nombre_recibido": nombre
    }


@app.get("/registro", tags=["Registro"])
def definir_cuenta(usuario: str = Query(
    min_length=3,
    max_length=20,
    pattern="^[a-zA-Z0-9_]+$"
)):
    return {
        "usuario_recibido": usuario
    }


@app.get("/registro/completo", tags=["Registro"])
def registro_completar(
    nombre: str = Query(min_length=3, max_length=30),
    edad: int = Query(ge=18),
    altura: float = Query(gt=0)
):
    return {
        "usuario": nombre,
        "edad": edad,
        "altura": altura
    }


# NUEVO: listar usuarios guardados en PostgreSQL
@app.get("/usuarios", response_model=list[UsuarioSalida],tags=["Usuarios"])
def lista_usuarios(db:Session= Depends(get_db)):
    usuario_db = db.query(UsuarioDB).all()

    return [
        {"nombre": usuario.nombre, "edad": usuario.edad, "id": usuario.id}
        for usuario in usuario_db
    ]



@app.post("/usuarios", status_code=201, response_model=UsuarioSalida, tags=["Usuarios"])
def crear_usuario_endpoint(usuario: UsuarioEntrada, db: Session = Depends(get_db)):
    email_existente = db.query(UsuarioDB).filter(
        UsuarioDB.email == usuario.email
    ).first()

    if email_existente is not None:
        raise HTTPException(
            status_code=409,
            detail="El email ya está registrado"
        )

    nuevo_usuario = UsuarioDB(
        nombre=usuario.nombre,
        edad=usuario.edad,
        password_hash=hash_password(usuario.password),
        email=usuario.email
    )

    db.add(nuevo_usuario)
    db.commit()
    db.refresh(nuevo_usuario)

    return nuevo_usuario


@app.get("/usuarios/{usuario_id}", tags=["Usuarios"])
def obtener_usuario_por_id(usuario_id: int):

    usuario = buscar_usuario(usuarios, usuario_id)

    if usuario is None:
        raise HTTPException(
            status_code=404,
            detail="Usuario no encontrado"
        )

    return usuario


@app.delete("/usuarios/{usuario_id}", tags=["Usuarios"])
def eliminar_usuario_endpoint(usuario_id: int, db: Session = Depends(get_db)):
    usuario_db = db.query(UsuarioDB).filter(UsuarioDB.id == usuario_id).first()

    if usuario_db is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    db.delete(usuario_db)
    db.commit()

    return {"mensaje": "Usuario eliminado correctamente"}


@app.put("/usuarios/{usuario_id}", response_model=UsuarioSalida, tags=["Usuarios"])
def actualizar_usuario_endpoint(usuario_id: int, usuario: UsuarioEntrada, db: Session= Depends(get_db)):
    usuario_db = db.query(UsuarioDB).filter(UsuarioDB.id == usuario_id).first()
    if usuario_db is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    usuario_db.nombre = usuario.nombre
    usuario_db.edad = usuario.edad
    db.commit()
    db.refresh(usuario_db)

    return usuario_db


@app.get("/usuarios/{usuario_id}/notificaciones",response_model=list[NotificacionSalida], tags=["Notificaciones"])
def lista_notificaciones_usuario(usuario_id: int,payload: dict = Depends(obtener_token), db: Session = Depends(get_db)):

    if int(payload.get("sub")) != usuario_id:
        raise HTTPException(status_code=403, detail="No tenés permiso para ver estas notificaciones")
    

    usuario_db = db.query(UsuarioDB).filter(UsuarioDB.id == usuario_id).first()

    if usuario_db is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    return usuario_db.notificaciones
    

@app.post("/usuarios/{usuario_id}/notificaciones", status_code=201, response_model=NotificacionSalida, tags=["Notificaciones"])
def crear_notificacion_endpoint(usuario_id: int, notificacion: NotificacionEntrada, payload: dict = Depends(obtener_token), db: Session = Depends(get_db)):

    if int(payload.get("sub")) != usuario_id:
        raise HTTPException(status_code=403, detail="No tenés permiso para crear notificaciones a este usuario")

    usuario_db = db.query(UsuarioDB).filter(UsuarioDB.id == usuario_id).first()

    if usuario_db is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    canal = CANALES[notificacion.canal]

    try:
        canal.validar(notificacion, usuario_db)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    nueva_notificacion = NotificacionDB(
        titulo=notificacion.titulo,
        contenido=notificacion.contenido,
        canal=notificacion.canal,
        usuario_id=usuario_id
    )

    db.add(nueva_notificacion)
    db.commit()
    db.refresh(nueva_notificacion)

    canal.enviar(notificacion)

    envio = EnvioDB(
        notificacion_id=nueva_notificacion.id,
        canal=nueva_notificacion.canal,
        estado="enviado"
    )
    db.add(envio)
    db.commit()

    return nueva_notificacion



@app.post("/login", tags=["Autenticación"])
def login_usuario(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    usuario = db.query(UsuarioDB).filter(
        UsuarioDB.email == form_data.username
    ).first()

    if usuario is None or usuario.password_hash is None:
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")

    if not verify_password(form_data.password, usuario.password_hash):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")

    access_token = create_access_token(data={"sub": str(usuario.id)})

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@app.get("/protegido", tags=["Autenticación"])
def endpoint_protegido(payload: dict = Depends(obtener_token)):
    return {
        "mensaje": "Acceso autorizado",
        "usuario_id": payload.get("sub")
    }


@app.put("/notificaciones/{notificacion_id}", response_model=NotificacionSalida, tags=["Notificaciones"])
def actualizar_notificacion_endpoint(
    notificacion_id: int,
    notificacion: NotificacionEntrada,
    payload: dict = Depends(obtener_token),
    db: Session = Depends(get_db)
):
    notificacion_db= db.query(NotificacionDB).filter(
        NotificacionDB.id == notificacion_id
    ).first()

    if notificacion_db is None:
        raise HTTPException(status_code=404, detail="Notificacion no encontrada")

    if notificacion_db.usuario_id != int(payload.get("sub")):
        raise HTTPException(status_code=403, detail="No tienes permiso para modificar esta notificacion")

    notificacion_db.titulo= notificacion.titulo
    notificacion_db.contenido= notificacion.contenido
    notificacion_db.canal= notificacion.canal
    db.commit()
    db.refresh(notificacion_db)

    return notificacion_db


@app.delete("/notificaciones/{notificacion_id}", tags=["Notificaciones"])
def borrar_notificacion_endpoint(
    notificacion_id: int,
    payload: dict = Depends(obtener_token),
    db: Session= Depends(get_db)
):
    notificacion_db= db.query(NotificacionDB).filter(
        NotificacionDB.id== notificacion_id
    ).first()

    if notificacion_db is None:
        raise HTTPException(status_code=404, detail="Notificacion no encontrada")

    if notificacion_db.usuario_id != int(payload.get("sub")):
        raise HTTPException(status_code=403, detail= "No tenes permiso para eliminar esta notificacion")

    db.delete(notificacion_db)
    db.commit()

    return {"mensaje":"Notificacion eliminada correctamente"}
