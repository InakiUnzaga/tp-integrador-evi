import os
import socket
import time
import psycopg
from flask import Flask, jsonify, redirect, render_template_string, request

app = Flask(__name__)

CONTENEDOR = socket.gethostname()

DB_USER = os.environ.get("POSTGRES_USER", "usuario_tp")
DB_PASS = os.environ.get("POSTGRES_PASSWORD", "clave_prueba_123")
DB_HOST = os.environ.get("DB_HOST", "db")
DB_NAME = os.environ.get("POSTGRES_DB", "visitas_db")

URL_DB = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:5432/{DB_NAME}"

PAGINA_HTML = """<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <title>Libro de visitas</title>
  <style>
    body { font-family: Arial, sans-serif; background: #f2f2f2; margin: 0; padding: 30px 15px; }
    .caja { max-width: 600px; margin: 0 auto; background: white; padding: 20px; border: 1px solid #ccc; border-radius: 4px; }
    h1 { margin-top: 0; font-size: 24px; }
    input, textarea { width: 100%; box-sizing: border-box; padding: 8px; margin-bottom: 10px; border: 1px solid #bbb; font-family: inherit; }
    button { padding: 8px 16px; background: #0056b3; color: white; border: none; cursor: pointer; }
    .mensaje { border-top: 1px solid #e5e5e5; padding: 10px 0; }
    .fecha { color: #666; font-size: 12px; }
    .pie { margin-top: 15px; padding-top: 10px; border-top: 1px solid #ccc; color: #555; font-size: 13px; }
  </style>
</head>
<body>
  <div class="caja">
    <h1>Libro de visitas</h1>
    <form method="post" action="/guardar">
      <input type="text" name="nombre" placeholder="Nombre" maxlength="60" required>
      <textarea name="comentario" rows="3" placeholder="Mensaje" maxlength="400" required></textarea>
      <button type="submit">Guardar</button>
    </form>

    <p>Mensajes cargados: <b>{{ visitas|length }}</b></p>

    {% for v in visitas %}
      <div class="mensaje">
        <b>{{ v[1] }}</b>: {{ v[2] }}<br>
        <span class="fecha">{{ v[3].strftime('%d/%m/%Y %H:%M') }}</span>
      </div>
    {% else %}
      <p class="fecha">Todavía no hay mensajes.</p>
    {% endfor %}

    <div class="pie">
      Contenedor: <code>{{ contenedor }}</code>
    </div>
  </div>
</body>
</html>
"""


def conectar():
    return psycopg.connect(URL_DB)


def iniciar_db():
    # Esperamos unos segundos por si postgres tarda en arrancar
    for i in range(10):
        try:
            with conectar() as conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS visitas (
                        id SERIAL PRIMARY KEY,
                        nombre VARCHAR(60) NOT NULL,
                        comentario VARCHAR(400) NOT NULL,
                        fecha TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
                    )
                    """
                )
            print("Tabla visitas lista")
            return
        except psycopg.OperationalError:
            print("Esperando conexion con PostgreSQL...")
            time.sleep(2)
    raise RuntimeError("No se pudo conectar a PostgreSQL")


@app.route("/", methods=["GET"])
def inicio():
    with conectar() as conn:
        filas = conn.execute(
            "SELECT id, nombre, comentario, fecha FROM visitas ORDER BY id DESC"
        ).fetchall()
    return render_template_string(PAGINA_HTML, visitas=filas, contenedor=CONTENEDOR)


@app.route("/guardar", methods=["POST"])
def guardar():
    nombre = request.form.get("nombre", "").strip()
    comentario = request.form.get("comentario", "").strip()
    if nombre and comentario:
        with conectar() as conn:
            conn.execute(
                "INSERT INTO visitas (nombre, comentario) VALUES (%s, %s)",
                (nombre[:60], comentario[:400]),
            )
    return redirect("/")


@app.route("/health", methods=["GET"])
def health():
    try:
        with conectar() as conn:
            conn.execute("SELECT 1")
        return jsonify(estado="ok", contenedor=CONTENEDOR)
    except psycopg.OperationalError:
        return jsonify(estado="error"), 503


iniciar_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
