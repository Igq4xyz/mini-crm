"""Contratos de entrada y salida."""

from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field

from app.config import PASSWORD_MAX_LENGTH
from app.domain import clientes as reglas_cliente
from app.domain import compras as reglas_compra


class Entrada(BaseModel):
    # El cliente no puede enviar id, fechas ni otros campos.
    model_config = ConfigDict(extra="forbid")


class Credenciales(Entrada):
    username: str = Field(max_length=50)
    password: str = Field(max_length=PASSWORD_MAX_LENGTH)


class ClienteEntrada(Entrada):
    nombre: Annotated[str, BeforeValidator(reglas_cliente.nombre)]
    apellidos: Annotated[str, BeforeValidator(reglas_cliente.apellidos)]
    telefono: Annotated[str | None, BeforeValidator(reglas_cliente.telefono_opcional)] = None
    email: Annotated[str | None, BeforeValidator(reglas_cliente.email)] = None


class CompraEntrada(Entrada):
    descripcion: Annotated[str, BeforeValidator(reglas_compra.descripcion)]
    importe: Annotated[Decimal, BeforeValidator(reglas_compra.importe)]


class Cliente(BaseModel):
    id: int
    nombre: str
    apellidos: str
    telefono: str | None
    email: str | None
    fecha_creacion: datetime
    fecha_actualizacion: datetime


class Compra(BaseModel):
    id: int
    cliente_id: int
    descripcion: str
    importe: Decimal  # se serializa como cadena
    fecha_compra: datetime
    fecha_creacion: datetime
    fecha_actualizacion: datetime


class Pagina[T](BaseModel):
    items: list[T]
    page: int
    page_size: int
    total: int
