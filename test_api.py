from fastapi.testclient import TestClient
from main import app
import uuid

client = TestClient(app)


def test_inicio():
    respuesta = client.get("/")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"mensaje": "Mi primera API funciona"}


def test_protegido_sin_token():
    respuesta = client.get("/protegido")
    assert respuesta.status_code == 401

def test_registro_y_login():
    email = f"test_{uuid.uuid4().hex[:8]}@mail.com"
    datos = {
        "nombre": "tester",
        "edad": 30,
        "telefono": "123456",
        "direccion": "calle 1",
        "password": "Prueba1234",
        "email": email,
    }

    registro = client.post("/usuarios", json=datos)
    assert registro.status_code == 201

    login = client.post("/login", data={"username": email, "password": "Prueba1234"})
    assert login.status_code == 200
    assert "access_token" in login.json()

def crear_usuario_y_token():
    email = f"test_{uuid.uuid4().hex[:8]}@mail.com"
    datos = {
        "nombre": "tester",
        "edad": 30,
        "telefono": "123456",
        "direccion": "calle 1",
        "password": "Prueba1234",
        "email": email,
    }
    registro = client.post("/usuarios", json=datos)
    usuario_id = registro.json()["id"]

    login = client.post("/login", data={"username": email, "password": "Prueba1234"})
    token = login.json()["access_token"]

    return usuario_id, {"Authorization": f"Bearer {token}"}


def test_crear_notificacion_email():
    usuario_id, headers = crear_usuario_y_token()
    respuesta = client.post(
        f"/usuarios/{usuario_id}/notificaciones",
        json={"titulo": "Hola", "contenido": "Prueba", "canal": "email"},
        headers=headers,
    )
    assert respuesta.status_code == 201
    assert respuesta.json()["canal"] == "email"


def test_sms_largo_es_rechazado():
    usuario_id, headers = crear_usuario_y_token()
    respuesta = client.post(
        f"/usuarios/{usuario_id}/notificaciones",
        json={"titulo": "SMS", "contenido": "a" * 161, "canal": "sms", "telefono": "3815551234"},
        headers=headers,
    )
    assert respuesta.status_code == 400


def test_no_puede_ver_notificaciones_de_otro_usuario():
    id_a, headers_a = crear_usuario_y_token()
    id_b, _ = crear_usuario_y_token()
    respuesta = client.get(f"/usuarios/{id_b}/notificaciones", headers=headers_a)
    assert respuesta.status_code == 403