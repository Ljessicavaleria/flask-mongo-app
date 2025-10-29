from flask import Flask, render_template, request, redirect, url_for, flash
from pymongo import MongoClient
from bson.objectid import ObjectId
import os

.app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET", "dev-secret")

# ✅ CADENA CORRECTA DE MONGODB ATLAS
MONGO_URI = os.environ.get("MONGO_URI", "mongodb+srv://lagospalmajessicavcbtis272_db_user:O4O5O6O7O8@ljess.nvwaegd.mongodb.net/escuela?retryWrites=true&w=majority&appName=Ljess")
client = MongoClient(MONGO_URI)
db = client.escuela

# Verificar conexión a MongoDB Atlas
try:
    client.admin.command('ping')
    print("✅ ¡Conectado exitosamente a MongoDB Atlas!")
    print("📊 Bases de datos disponibles:", client.list_database_names())
except Exception as e:
    print(f"❌ Error de conexión: {e}")


def to_str_id(doc):
    if not doc:
        return None
    doc['id'] = str(doc['_id'])
    return doc

def to_str_list(cursor):
    return [to_str_id(d) for d in cursor]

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
        correo = request.form.get("correo", "").strip()  # Nuevo campo
        
        # Validaciones
        if not nombre:
            flash("El nombre es obligatorio.", "danger")
            return render_template("create.html")
        
        if not edad or not edad.isdigit():
            flash("La edad debe ser un número válido.", "danger")
            return render_template("create.html")
        
        if not grupo:
            flash("El grupo es obligatorio.", "danger")
            return render_template("create.html")
        
        try:
            promedio = float(promedio) if promedio else None
            if promedio is None or promedio < 0 or promedio > 10:
                flash("El promedio debe estar entre 0 y 10.", "danger")
                return render_template("create.html")
        except:
            flash("El promedio debe ser un número válido.", "danger")
            return render_template("create.html")
        
        if not correo or '@' not in correo:
            flash("Ingrese un correo electrónico válido.", "danger")
            return render_template("create.html")

        alumno = {
            "nombre": nombre,
            "edad": int(edad),
            "grupo": grupo,
            "promedio": promedio,
            "correo": correo  # Nuevo campo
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
        correo = request.form.get("correo", "").strip()  # Nuevo campo
        
        # Validaciones
        if not nombre:
            flash("El nombre es obligatorio.", "danger")
            return render_template("edit.html", alumno=to_str_id(alumno))
        
        if not edad or not edad.isdigit():
            flash("La edad debe ser un número válido.", "danger")
            return render_template("edit.html", alumno=to_str_id(alumno))
        
        if not grupo:
            flash("El grupo es obligatorio.", "danger")
            return render_template("edit.html", alumno=to_str_id(alumno))
        
        try:
            promedio = float(promedio) if promedio else None
            if promedio is None or promedio < 0 or promedio > 10:
                flash("El promedio debe estar entre 0 y 10.", "danger")
                return render_template("edit.html", alumno=to_str_id(alumno))
        except:
            flash("El promedio debe ser un número válido.", "danger")
            return render_template("edit.html", alumno=to_str_id(alumno))
        
        if not correo or '@' not in correo:
            flash("Ingrese un correo electrónico válido.", "danger")
            return render_template("edit.html", alumno=to_str_id(alumno))

        update = {
            "nombre": nombre,
            "edad": int(edad),
            "grupo": grupo,
            "promedio": promedio,
            "correo": correo  # Nuevo campo
        }
        db.alumnos.update_one({"_id": ObjectId(id)}, {"$set": update})
        flash("Alumno actualizado.", "success")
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

if __name__ == "__main__": 
    app.run(debug=True)