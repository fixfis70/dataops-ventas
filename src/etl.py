import csv, os, sqlite3

COLUMNAS = ["id", "fecha", "producto", "cantidad", "precio"]

def leer(ruta):
    with open(ruta, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def validar(filas):
    if not filas:
        raise ValueError("El archivo no tiene datos")
    ids = set()
    for f in filas:
        if any(not f.get(c) for c in COLUMNAS):
            raise ValueError(f"Campo vacio en la fila {f}")
        if f["id"] in ids:
            raise ValueError(f"Id duplicado: {f['id']}")
        if int(f["cantidad"]) <= 0 or float(f["precio"]) <= 0:
            raise ValueError(f"Cantidad o precio invalido en id {f['id']}")
        ids.add(f["id"])
    return filas

def cargar(filas, bd):
    os.makedirs(os.path.dirname(bd) or ".", exist_ok=True)
    con = sqlite3.connect(bd)
    with con:
        con.execute("CREATE TABLE IF NOT EXISTS ventas (id INTEGER PRIMARY KEY, fecha TEXT, producto TEXT, cantidad INTEGER, precio REAL, total REAL)")
        for f in filas:
            total = round(int(f["cantidad"]) * float(f["precio"]), 2)
            con.execute("INSERT OR REPLACE INTO ventas VALUES (?,?,?,?,?,?)",
                        [f[c] for c in COLUMNAS] + [total])
    n = con.execute("SELECT COUNT(*) FROM ventas").fetchone()[0]
    con.close()
    return n

if __name__ == "__main__":
    filas = validar(leer("datos/ventas.csv"))
    print("Filas cargadas:", cargar(filas, "salida/ventas.db"))