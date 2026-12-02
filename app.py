import os
import sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort

app = Flask(__name__)
app.secret_key = "autobuses-itla"
DB = os.environ.get("BUS_DB", "autobuses.db")


def conectar():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    return db


def iniciar_db():
    with conectar() as db:
        db.execute("CREATE TABLE IF NOT EXISTS usuarios (id INTEGER PRIMARY KEY AUTOINCREMENT, usuario TEXT UNIQUE, clave TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS autobuses (id INTEGER PRIMARY KEY AUTOINCREMENT, placa TEXT UNIQUE, marca TEXT, capacidad INTEGER)")
        db.execute("INSERT OR IGNORE INTO usuarios (usuario, clave) VALUES (?, ?)", ("admin", "admin123"))


def login_requerido(funcion):
    @wraps(funcion)
    def revisar(*args, **kwargs):
        if "usuario" not in session:
            return redirect(url_for("login"))
        return funcion(*args, **kwargs)
    return revisar


def validar(placa, marca, capacidad):
    if not placa or not marca or not capacidad:
        return "Completa todos los campos"

    try:
        capacidad = int(capacidad)
    except ValueError:
        return "La capacidad debe ser un numero"

    if capacidad < 1 or capacidad > 100:
        return "La capacidad debe estar entre 1 y 100"

    return None


@app.route("/")
def inicio():
    if "usuario" in session:
        return redirect(url_for("autobuses"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form.get("usuario", "").strip()
        clave = request.form.get("clave", "")

        with conectar() as db:
            cuenta = db.execute(
                "SELECT * FROM usuarios WHERE usuario = ? AND clave = ?",
                (usuario, clave)
            ).fetchone()

        if cuenta:
            session["usuario"] = usuario
            return redirect(url_for("autobuses"))

        flash("Usuario o contraseña incorrectos", "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/buses")
@login_requerido
def autobuses():
    with conectar() as db:
        lista = db.execute("SELECT * FROM autobuses ORDER BY id DESC").fetchall()

    return render_template("buses.html", lista=lista)


@app.route("/buses/nuevo", methods=["GET", "POST"])
@login_requerido
def nuevo_bus():
    if request.method == "POST":
        placa = request.form.get("placa", "").strip().upper()
        marca = request.form.get("marca", "").strip()
        capacidad = request.form.get("capacidad", "").strip()

        error = validar(placa, marca, capacidad)

        if error:
            flash(error, "error")
            return render_template("formulario.html", bus=None)

        try:
            with conectar() as db:
                db.execute(
                    "INSERT INTO autobuses (placa, marca, capacidad) VALUES (?, ?, ?)",
                    (placa, marca, int(capacidad))
                )

            flash("Autobus registrado correctamente", "success")
            return redirect(url_for("autobuses"))

        except sqlite3.IntegrityError:
            flash("Esa placa ya esta registrada", "error")

    return render_template("formulario.html", bus=None)


@app.route("/buses/<int:id>/editar", methods=["GET", "POST"])
@login_requerido
def editar_bus(id):
    with conectar() as db:
        bus = db.execute("SELECT * FROM autobuses WHERE id = ?", (id,)).fetchone()

    if bus is None:
        abort(404)

    if request.method == "POST":
        placa = request.form.get("placa", "").strip().upper()
        marca = request.form.get("marca", "").strip()
        capacidad = request.form.get("capacidad", "").strip()

        error = validar(placa, marca, capacidad)

        if error:
            flash(error, "error")
            return render_template("formulario.html", bus=bus)

        try:
            with conectar() as db:
                db.execute(
                    "UPDATE autobuses SET placa = ?, marca = ?, capacidad = ? WHERE id = ?",
                    (placa, marca, int(capacidad), id)
                )

            flash("Autobus actualizado correctamente", "success")
            return redirect(url_for("autobuses"))

        except sqlite3.IntegrityError:
            flash("Esa placa ya esta registrada", "error")

    return render_template("formulario.html", bus=bus)


@app.route("/buses/<int:id>/eliminar", methods=["POST"])
@login_requerido
def eliminar_bus(id):
    with conectar() as db:
        bus = db.execute("SELECT * FROM autobuses WHERE id = ?", (id,)).fetchone()

        if bus is None:
            abort(404)

        db.execute("DELETE FROM autobuses WHERE id = ?", (id,))

    flash("Autobus eliminado correctamente", "success")
    return redirect(url_for("autobuses"))


@app.route("/__test__/reset", methods=["POST"])
def reset_pruebas():
    if os.environ.get("TESTING_MODE") != "1":
        abort(404)

    with conectar() as db:
        db.execute("DELETE FROM autobuses")
        db.execute("DELETE FROM usuarios")
        db.execute(
            "INSERT INTO usuarios (usuario, clave) VALUES (?, ?)",
            ("admin", "admin123")
        )

    return {"resultado": "ok"}


if __name__ == "__main__":
    iniciar_db()
    app.run(host="127.0.0.1", port=5001, debug=False, use_reloader=False)
