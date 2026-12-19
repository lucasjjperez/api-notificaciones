from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime, timezone


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(50), nullable=False)
    edad = Column(Integer, nullable=False)
    notificaciones = relationship("Notificacion", back_populates="usuario")
    password_hash = Column(String(255), nullable=True)
    email = Column(String(255), nullable=True, unique=True)

class Notificacion(Base):
    __tablename__ = "notificaciones"

    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String(100), nullable=False)
    contenido = Column(String, nullable=False)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    usuario = relationship("Usuario", back_populates="notificaciones")
    canal = Column(String(20), nullable=False, server_default="email")


class EnvioNotificacion(Base):
    __tablename__ = "envios"

    id = Column(Integer, primary_key=True, index=True)
    notificacion_id = Column(Integer, ForeignKey("notificaciones.id"), nullable=False)
    canal = Column(String(20), nullable=False)
    estado = Column(String(20), nullable=False)
    fecha = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)