from flask import Flask, render_template, request, redirect, url_for, flash
import pyodbc

app = Flask(__name__)
app.secret_key = "zfJ3@1V!92Lqw&l#8yZZ"

# ============================================================
#                   CONEXIÓN A SQL SERVER
# ============================================================
def get_connection():
    return pyodbc.connect(
        "DRIVER={SQL Server};"
        "SERVER=GIOV4;"
        "DATABASE=PINTEGRADORF2;"
        "Trusted_Connection=yes;"
    )

# ============================================================
#          FUNCIONES UTILITARIAS PARA COMBOS
# ============================================================
def obtener_parroquias():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_parroquia, nombre FROM PARROQUIA ORDER BY nombre")
    data = cur.fetchall()
    conn.close()
    return data

def obtener_catequizandos():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT id_catequizando, nombres + ' ' + apellidos 
        FROM CATEQUIZANDO ORDER BY nombres
    """)
    data = cur.fetchall()
    conn.close()
    return data

def obtener_niveles():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_nivel, nombre_nivel FROM NIVELCATEQUESIS ORDER BY id_nivel")
    data = cur.fetchall()
    conn.close()
    return data

# ============================================================
#                     HOME
# ============================================================
@app.route("/")
def index():
    return render_template("index.html")

# ============================================================
#                CRUD CATEQUIZANDO (SIN IDs)
# ============================================================
@app.route("/catequizandos")
def listar_catequizandos():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT c.id_catequizando, c.nombres, c.apellidos, c.fecha_nacimiento,
               c.id_parroquia, p.nombre AS nombre_parroquia
        FROM CATEQUIZANDO c
        INNER JOIN PARROQUIA p ON c.id_parroquia = p.id_parroquia
        ORDER BY c.id_catequizando
    """)
    data = cur.fetchall()
    conn.close()
    return render_template("catequizandos_list.html", catequizandos=data)

@app.route("/catequizandos/nuevo", methods=["GET"])
def nuevo_catequizando():
    return render_template(
        "catequizandos_form.html",
        catequizando=None,
        parroquias=obtener_parroquias(),
        form_action=url_for("crear_catequizando")
    )

@app.route("/catequizandos/nuevo", methods=["POST"])
def crear_catequizando():
    nombres = request.form.get("nombres")
    apellidos = request.form.get("apellidos")
    fecha = request.form.get("fecha_nacimiento")
    id_parroquia = request.form.get("id_parroquia")

    if not (nombres and apellidos and fecha and id_parroquia):
        flash("Todos los campos son obligatorios.", "error")
        return redirect(url_for("nuevo_catequizando"))

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO CATEQUIZANDO (nombres, apellidos, fecha_nacimiento, id_parroquia)
        VALUES (?, ?, ?, ?)
    """, (nombres, apellidos, fecha, int(id_parroquia)))
    conn.commit()
    conn.close()

    flash("Catequizando registrado.", "success")
    return redirect(url_for("listar_catequizandos"))

@app.route("/catequizandos/editar/<int:id>", methods=["GET"])
def editar_catequizando(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT id_catequizando, nombres, apellidos, fecha_nacimiento, id_parroquia
        FROM CATEQUIZANDO WHERE id_catequizando=?
    """, (id,))
    data = cur.fetchone()
    conn.close()

    return render_template(
        "catequizandos_form.html",
        catequizando=data,
        parroquias=obtener_parroquias(),
        form_action=url_for("actualizar_catequizando", id=id)
    )

@app.route("/catequizandos/editar/<int:id>", methods=["POST"])
def actualizar_catequizando(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE CATEQUIZANDO
        SET nombres=?, apellidos=?, fecha_nacimiento=?, id_parroquia=?
        WHERE id_catequizando=?
    """, (
        request.form.get("nombres"),
        request.form.get("apellidos"),
        request.form.get("fecha_nacimiento"),
        int(request.form.get("id_parroquia")),
        id
    ))
    conn.commit()
    conn.close()

    flash("Catequizando actualizado.", "success")
    return redirect(url_for("listar_catequizandos"))

@app.route("/catequizandos/eliminar/<int:id>", methods=["POST"])
def eliminar_catequizando(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM CATEQUIZANDO WHERE id_catequizando=?", (id,))
    conn.commit()
    conn.close()
    flash("Catequizando eliminado.", "success")
    return redirect(url_for("listar_catequizandos"))

# ============================================================
#                CRUD SACRAMENTO (SIN IDs)
# ============================================================

@app.route("/sacramentos")
def listar_sacramentos():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_sacramento, nombre_sacramento, descripcion FROM SACRAMENTO")
    data = cur.fetchall()
    conn.close()
    return render_template("sacramento_list.html", sacramentos=data)

@app.route("/sacramentos/nuevo", methods=["GET"])
def nuevo_sacramento():
    return render_template(
        "sacramento_form.html",
        sacramento=None,
        form_action=url_for("crear_sacramento")
    )

@app.route("/sacramentos/nuevo", methods=["POST"])
def crear_sacramento():
    nombre = request.form.get("nombre_sacramento")
    descripcion = request.form.get("descripcion")

    if not nombre:
        flash("El nombre es obligatorio.", "error")
        return redirect(url_for("nuevo_sacramento"))

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO SACRAMENTO (nombre_sacramento, descripcion)
        VALUES (?, ?)
    """, (nombre, descripcion))
    conn.commit()
    conn.close()

    flash("Sacramento creado.", "success")
    return redirect(url_for("listar_sacramentos"))

@app.route("/sacramentos/editar/<int:id>", methods=["GET"])
def editar_sacramento(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_sacramento, nombre_sacramento, descripcion FROM SACRAMENTO WHERE id_sacramento=?", (id,))
    data = cur.fetchone()
    conn.close()

    return render_template(
        "sacramento_form.html",
        sacramento=data,
        form_action=url_for("actualizar_sacramento", id=id)
    )

@app.route("/sacramentos/editar/<int:id>", methods=["POST"])
def actualizar_sacramento(id):
    nombre = request.form.get("nombre_sacramento")
    descripcion = request.form.get("descripcion")

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE SACRAMENTO SET nombre_sacramento=?, descripcion=?
        WHERE id_sacramento=?
    """, (nombre, descripcion, id))
    conn.commit()
    conn.close()

    flash("Sacramento actualizado.", "success")
    return redirect(url_for("listar_sacramentos"))

@app.route("/sacramentos/eliminar/<int:id>", methods=["POST"])
def eliminar_sacramento(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM SACRAMENTO WHERE id_sacramento=?", (id,))
    conn.commit()
    conn.close()

    flash("Sacramento eliminado.", "success")
    return redirect(url_for("listar_sacramentos"))

# ============================================================
#                CRUD CATEQUISTA (SIN IDs)
# ============================================================

@app.route("/catequistas")
def listar_catequistas():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT c.id_catequista, c.nombres, c.apellidos, c.telefono, c.email, c.rol,
               p.nombre
        FROM CATEQUISTA c
        JOIN PARROQUIA p ON c.PARROQUIA_id_parroquia = p.id_parroquia
    """)
    data = cur.fetchall()
    conn.close()

    return render_template("catequista_list.html", catequistas=data)

@app.route("/catequistas/nuevo", methods=["GET"])
def nuevo_catequista():
    return render_template(
        "catequista_form.html",
        catequista=None,
        parroquias=obtener_parroquias(),
        form_action=url_for("crear_catequista")
    )

@app.route("/catequistas/nuevo", methods=["POST"])
def crear_catequista():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO CATEQUISTA (nombres, apellidos, telefono, email, rol, PARROQUIA_id_parroquia)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        request.form.get("nombres"),
        request.form.get("apellidos"),
        request.form.get("telefono"),
        request.form.get("email"),
        request.form.get("rol"),
        int(request.form.get("id_parroquia"))
    ))
    conn.commit()
    conn.close()

    flash("Catequista registrado.", "success")
    return redirect(url_for("listar_catequistas"))

@app.route("/catequistas/editar/<int:id>", methods=["GET"])
def editar_catequista(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT id_catequista, nombres, apellidos, telefono, email, rol, PARROQUIA_id_parroquia
        FROM CATEQUISTA WHERE id_catequista=?
    """, (id,))
    data = cur.fetchone()
    conn.close()

    return render_template(
        "catequista_form.html",
        catequista=data,
        parroquias=obtener_parroquias(),
        form_action=url_for("actualizar_catequista", id=id)
    )

@app.route("/catequistas/editar/<int:id>", methods=["POST"])
def actualizar_catequista(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE CATEQUISTA
        SET nombres=?, apellidos=?, telefono=?, email=?, rol=?, PARROQUIA_id_parroquia=?
        WHERE id_catequista=?
    """, (
        request.form.get("nombres"),
        request.form.get("apellidos"),
        request.form.get("telefono"),
        request.form.get("email"),
        request.form.get("rol"),
        int(request.form.get("id_parroquia")),
        id
    ))
    conn.commit()
    conn.close()

    flash("Catequista actualizado.", "success")
    return redirect(url_for("listar_catequistas"))

@app.route("/catequistas/eliminar/<int:id>", methods=["POST"])
def eliminar_catequista(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM CATEQUISTA WHERE id_catequista=?", (id,))
    conn.commit()
    conn.close()

    flash("Catequista eliminado.", "success")
    return redirect(url_for("listar_catequistas"))

# ============================================================
#                CRUD REPRESENTANTE (SIN IDs)
# ============================================================

@app.route("/representantes")
def listar_representantes():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_representante, nombres, apellidos, telefono, email FROM REPRESENTANTE")
    data = cur.fetchall()
    conn.close()
    return render_template("representante_list.html", representantes=data)

@app.route("/representantes/nuevo", methods=["GET"])
def nuevo_representante():
    return render_template(
        "representante_form.html",
        representante=None,
        form_action=url_for("crear_representante")
    )

@app.route("/representantes/nuevo", methods=["POST"])
def crear_representante():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO REPRESENTANTE (nombres, apellidos, telefono, email)
        VALUES (?, ?, ?, ?)
    """, (
        request.form.get("nombres"),
        request.form.get("apellidos"),
        request.form.get("telefono"),
        request.form.get("email")
    ))
    conn.commit()
    conn.close()

    flash("Representante registrado.", "success")
    return redirect(url_for("listar_representantes"))

@app.route("/representantes/editar/<int:id>", methods=["GET"])
def editar_representante(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT id_representante, nombres, apellidos, telefono, email 
        FROM REPRESENTANTE WHERE id_representante=?
    """, (id,))
    data = cur.fetchone()
    conn.close()

    return render_template(
        "representante_form.html",
        representante=data,
        form_action=url_for("actualizar_representante", id=id)
    )

@app.route("/representantes/editar/<int:id>", methods=["POST"])
def actualizar_representante(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE REPRESENTANTE
        SET nombres=?, apellidos=?, telefono=?, email=?
        WHERE id_representante=?
    """, (
        request.form.get("nombres"),
        request.form.get("apellidos"),
        request.form.get("telefono"),
        request.form.get("email"),
        id
    ))
    conn.commit()
    conn.close()

    flash("Representante actualizado.", "success")
    return redirect(url_for("listar_representantes"))

@app.route("/representantes/eliminar/<int:id>", methods=["POST"])
def eliminar_representante(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM REPRESENTANTE WHERE id_representante=?", (id,))
    conn.commit()
    conn.close()

    flash("Representante eliminado.", "success")
    return redirect(url_for("listar_representantes"))

# ============================================================
#                CRUD INSCRIPCIÓN (SIN IDs)
# ============================================================

@app.route("/inscripciones")
def listar_inscripciones():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT i.id_inscripcion, i.fecha_inscripcion, i.monto_pago, i.estadoi_pago,
               i.periodo, c.nombres + ' ' + c.apellidos AS catequizando,
               n.nombre_nivel
        FROM INSCRIPCION i
        JOIN CATEQUIZANDO c ON c.id_catequizando = i.CATEQUIZANDO_id_catequizando
        JOIN NIVELCATEQUESIS n ON n.id_nivel = i.NIVELCATEQUESIS_id_nivel
    """)
    data = cur.fetchall()
    conn.close()
    return render_template("inscripcion_list.html", inscripciones=data)

@app.route("/inscripciones/nuevo", methods=["GET"])
def nuevo_inscripcion():
    return render_template(
        "inscripcion_form.html",
        inscripcion=None,
        catequizandos=obtener_catequizandos(),
        niveles=obtener_niveles(),
        form_action=url_for("crear_inscripcion")
    )

@app.route("/inscripciones/nuevo", methods=["POST"])
def crear_inscripcion():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO INSCRIPCION 
        (fecha_inscripcion, monto_pago, estadoi_pago, periodo, CATEQUIZANDO_id_catequizando, NIVELCATEQUESIS_id_nivel)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        request.form.get("fecha_inscripcion"),
        request.form.get("monto_pago"),
        request.form.get("estadoi_pago"),
        request.form.get("periodo"),
        int(request.form.get("id_catequizando")),
        int(request.form.get("id_nivel"))
    ))
    conn.commit()
    conn.close()

    flash("Inscripción creada.", "success")
    return redirect(url_for("listar_inscripciones"))

@app.route("/inscripciones/editar/<int:id>", methods=["GET"])
def editar_inscripcion(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT id_inscripcion, fecha_inscripcion, monto_pago, estadoi_pago, periodo,
               CATEQUIZANDO_id_catequizando, NIVELCATEQUESIS_id_nivel
        FROM INSCRIPCION WHERE id_inscripcion=?
    """, (id,))
    data = cur.fetchone()
    conn.close()

    return render_template(
        "inscripcion_form.html",
        inscripcion=data,
        catequizandos=obtener_catequizandos(),
        niveles=obtener_niveles(),
        form_action=url_for("actualizar_inscripcion", id=id)
    )

@app.route("/inscripciones/editar/<int:id>", methods=["POST"])
def actualizar_inscripcion(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE INSCRIPCION
        SET fecha_inscripcion=?, monto_pago=?, estadoi_pago=?, periodo=?,
            CATEQUIZANDO_id_catequizando=?, NIVELCATEQUESIS_id_nivel=?
        WHERE id_inscripcion=?
    """, (
        request.form.get("fecha_inscripcion"),
        request.form.get("monto_pago"),
        request.form.get("estadoi_pago"),
        request.form.get("periodo"),
        int(request.form.get("id_catequizando")),
        int(request.form.get("id_nivel")),
        id
    ))
    conn.commit()
    conn.close()

    flash("Inscripción actualizada.", "success")
    return redirect(url_for("listar_inscripciones"))

@app.route("/inscripciones/eliminar/<int:id>", methods=["POST"])
def eliminar_inscripcion(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM INSCRIPCION WHERE id_inscripcion=?", (id,))
    conn.commit()
    conn.close()

    flash("Inscripción eliminada.", "success")
    return redirect(url_for("listar_inscripciones"))

# ============================================================
#                   EJECUTAR SERVIDOR
# ============================================================
if __name__ == "__main__":
    app.run(debug=True)
