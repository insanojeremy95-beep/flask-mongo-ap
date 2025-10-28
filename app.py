from flask import Flask, render_template, request, redirect, url_for, flash
from pymongo import MongoClient
from bson.objectid import ObjectId
import os

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET", "dev-secret")

# ---------------------------------------------------------
# 🔹 CONEXIÓN A MONGODB ATLAS
# ---------------------------------------------------------
# Usuario: Escuela
# Contraseña: 6WvI57hqIhemZKfe
MONGO_URI = "mongodb+srv://Escuela:6WvI57hqIhemZKfe@cluster0.hkgf2k1.mongodb.net/escuela?retryWrites=true&w=majority"

# Conexión al cluster
client = MongoClient(MONGO_URI)
db = client.get_default_database()

# ---------------------------------------------------------
# 🔹 FUNCIONES AUXILIARES
# ---------------------------------------------------------
def to_str_id(doc):
    if not doc:
        return None
    doc['id'] = str(doc['_id'])
    return doc

def to_str_list(cursor):
    return [to_str_id(d) for d in cursor]

# ---------------------------------------------------------
# 🔹 RUTAS DE LA APLICACIÓN
# ---------------------------------------------------------
@app.route("/")
def index():
    alumnos = to_str_list(db.alumnos.find().sort("nombre", 1))
    return render_template("index.html", alumnos=alumnos)

@app.route("/alumnos/new", methods=["GET", "POST"])
def create_alumno():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        edad = request.form.get("edad", "").strip()
        grupo = request.form.get("grupo", "").strip()
        promedio = request.form.get("promedio", "").strip()
        correo = request.form.get("correo", "").strip()

        try:
            promedio = float(promedio) if promedio else None
        except ValueError:
            promedio = None

        if promedio is not None and (promedio < 0 or promedio > 10):
            flash("El promedio debe estar entre 0 y 10.", "danger")
            return redirect(url_for("create_alumno"))

        alumno = {
            "nombre": nombre,
            "edad": int(edad) if edad.isdigit() else None,
            "grupo": grupo,
            "promedio": promedio,
            "correo": correo
        }

        db.alumnos.insert_one(alumno)
        flash("Alumno creado correctamente.", "success")
        return redirect(url_for("index"))

    return render_template("create.html")

@app.route("/alumnos/<id>")
def view_alumno(id):
    try:
        alumno = db.alumnos.find_one({"_id": ObjectId(id)})
    except:
        alumno = None
    if not alumno:
        flash("Alumno no encontrado.", "danger")
        return redirect(url_for("index"))
    alumno = to_str_id(alumno)
    return render_template("view.html", alumno=alumno)

@app.route("/alumnos/edit/<id>", methods=["GET", "POST"])
def edit_alumno(id):
    try:
        alumno = db.alumnos.find_one({"_id": ObjectId(id)})
    except:
        alumno = None
    if not alumno:
        flash("Alumno no encontrado.", "danger")
        return redirect(url_for("index"))

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        edad = request.form.get("edad", "").strip()
        grupo = request.form.get("grupo", "").strip()
        promedio = request.form.get("promedio", "").strip()
        correo = request.form.get("correo", "").strip()

        try:
            promedio = float(promedio) if promedio else None
        except ValueError:
            promedio = None

        if promedio is not None and (promedio < 0 or promedio > 10):
            flash("El promedio debe estar entre 0 y 10.", "danger")
            return redirect(url_for("edit_alumno", id=id))

        update = {
            "nombre": nombre,
            "edad": int(edad) if edad.isdigit() else None,
            "grupo": grupo,
            "promedio": promedio,
            "correo": correo
        }

        db.alumnos.update_one({"_id": ObjectId(id)}, {"$set": update})
        flash("Alumno actualizado correctamente.", "success")
        return redirect(url_for("index"))

    alumno = to_str_id(alumno)
    return render_template("edit.html", alumno=alumno)

@app.route("/alumnos/delete/<id>", methods=["POST"])
def delete_alumno(id):
    try:
        db.alumnos.delete_one({"_id": ObjectId(id)})
        flash("Alumno eliminado.", "info")
    except Exception as e:
        flash("Error al eliminar: " + str(e), "danger")
    return redirect(url_for("index"))

# ---------------------------------------------------------
# 🔹 INICIO DE LA APLICACIÓN
# ---------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
