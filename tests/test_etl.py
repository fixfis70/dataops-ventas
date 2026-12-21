import csv
import sqlite3

import pytest

from src.etl import cargar, leer, validar


def escribir_csv(ruta, filas):
    columnas = ["id", "fecha", "producto", "cantidad", "precio"]
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columnas)
        writer.writeheader()
        writer.writerows(filas)


def fila_base(**cambios):
    fila = {
        "id": "1",
        "fecha": "2026-12-01",
        "producto": "Arroz",
        "cantidad": "2",
        "precio": "4.50",
    }
    fila.update(cambios)
    return fila


def test_leer_archivo_csv(tmp_path):
    ruta = tmp_path / "ventas.csv"
    escribir_csv(ruta, [fila_base()])

    filas = leer(ruta)

    assert len(filas) == 1
    assert filas[0]["producto"] == "Arroz"


def test_validar_archivo_real():
    filas = leer("datos/ventas.csv")

    assert validar(filas) == filas
    assert len(filas) >= 1


def test_validar_rechaza_archivo_vacio():
    with pytest.raises(ValueError, match="no tiene datos"):
        validar([])


def test_validar_rechaza_campo_vacio():
    with pytest.raises(ValueError, match="Campo vacio"):
        validar([fila_base(producto="")])


def test_validar_rechaza_id_duplicado():
    with pytest.raises(ValueError, match="Id duplicado"):
        validar([fila_base(id="1"), fila_base(id="1")])


@pytest.mark.parametrize(
    "cantidad,precio",
    [("0", "4.50"), ("-3", "4.50"), ("2", "0"), ("2", "-1.50")],
)
def test_validar_rechaza_cantidad_o_precio_invalido(cantidad, precio):
    with pytest.raises(ValueError, match="Cantidad o precio invalido"):
        validar([fila_base(cantidad=cantidad, precio=precio)])


def test_cargar_crea_bd_y_calcula_total(tmp_path):
    bd = tmp_path / "salida" / "ventas.db"
    filas = [
        fila_base(cantidad="10", precio="4.50"),
        fila_base(id="2", producto="Aceite", cantidad="5", precio="9.80"),
    ]

    total = cargar(validar(filas), str(bd))

    assert total == 2
    assert bd.exists()
    con = sqlite3.connect(bd)
    try:
        fila = con.execute(
            "SELECT id, producto, total FROM ventas WHERE id = 1"
        ).fetchone()
    finally:
        con.close()
    assert fila == (1, "Arroz", 45.0)


def test_cargar_es_idempotente(tmp_path):
    bd = tmp_path / "ventas.db"
    filas = [fila_base(), fila_base(id="2")]

    assert cargar(filas, str(bd)) == 2
    assert cargar(filas, str(bd)) == 2
