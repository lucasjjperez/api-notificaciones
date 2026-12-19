
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel


router = APIRouter(
    prefix="/clientes",
    tags=["Clientes"]
)


class ClienteEntrada(BaseModel):
    nombre: str
    edad: int
    telefono: str
    direccion: str


class ClienteSalida(BaseModel):
    nombre: str
    edad: int


clientes = []


@router.post("/", status_code=201, response_model=ClienteSalida)
def crear_cliente(cliente: ClienteEntrada):
    clientes.append(cliente)

    return cliente


@router.get("/clientes", response_model=list[ClienteSalida])
def listar_clientes():
    return clientes


@router.get("/clientes/{cliente_id}", response_model=ClienteSalida)
def consultar_cliente(cliente_id: int):

    if cliente_id < 0 or cliente_id >= len(clientes):
        raise HTTPException(
            status_code=404,
            detail="Cliente no encontrado"
        )

    return clientes[cliente_id]


@router.delete("/clientes/{cliente_id}")
def eliminar_cliente(cliente_id: int):

    if cliente_id < 0 or cliente_id >= len(clientes):
        raise HTTPException(
            status_code=404,
            detail="Cliente no encontrado"
        )

    clientes.pop(cliente_id)

    return {"mensaje": "Cliente eliminado correctamente"}


@router.put("/clientes/{cliente_id}", response_model=ClienteSalida)
def actualizar_cliente(cliente_id: int, cliente_actualizado: ClienteEntrada):

    if cliente_id < 0 or cliente_id >= len(clientes):
        raise HTTPException(
            status_code=404,
            detail="Cliente no encontrado"
        )

    clientes[cliente_id] = cliente_actualizado

    return cliente_actualizado
