from flask import Flask, render_template, request, redirect, url_for, session, flash
from functools import wraps
from dotenv import load_dotenv

import bcrypt
import os

from db.conexion import conectar


load_dotenv()

app = Flask(__name__)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.secret_key = os.getenv("SECRET_KEY")



DB_HOST = os.getenv("DB_HOST")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")

def login_requerido(f):
    @wraps(f)
    def funcion_decorada(*args, **kwargs):

        if "id_usuario" not in session:
            flash("Debe iniciar sesión", "warning")
            return redirect(url_for("formulario_login"))
        return f(*args, **kwargs)
    return funcion_decorada

@app.route("/")
def pantalla_principal():
    return render_template("pantalla_principal.html")

#Registro de usuarios
@app.route("/registro", methods=["GET"])
def formulario_registro():
    return render_template("registro.html")

@app.route("/registro", methods=["POST"])
def registrar():
    nombre = request.form["nombre"]
    correoElectronico = request.form["correoElectronico"]
    password = request.form["password"]

    conexion = conectar()
    cursor = conexion.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM usuarios WHERE correoElectronico = %s",
        (correoElectronico,)
    )

    usuario_existente = cursor.fetchone()

    if usuario_existente:
        cursor.close()
        conexion.close()
        flash("Este correo electrónico ya está registrado.", "danger")
        return redirect(url_for("formulario_registro"))

    
    salt = bcrypt.gensalt()
    password_hash = bcrypt.hashpw(password.encode('utf-8'), salt)


    cursor.execute(
        """
        INSERT INTO usuarios(nombre, correoElectronico, password)
        VALUES(%s, %s, %s)
        """,
        (nombre, correoElectronico, password_hash.decode('utf-8'))
    )

    conexion.commit()
    cursor.close()
    conexion.close()

    flash("¡Registro exitoso! Por favor inicia sesión.", "success")
    return redirect(url_for("formulario_login"))

#Login de usuarios
@app.route("/login", methods=["GET"])
def formulario_login():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():
    if "id_usuario" in session:
        return redirect(url_for("panel_principal"))
    
    correoElectronico = request.form["correoElectronico"]
    password = request.form["password"]

    conexion = conectar()
    cursor = conexion.cursor(dictionary=True)


    cursor.execute(
        """
        SELECT * FROM usuarios
        WHERE correoElectronico = %s
        """,
        (correoElectronico,)
    )

    usuario_encontrado = cursor.fetchone()
    cursor.close()
    conexion.close()


    if usuario_encontrado and bcrypt.checkpw(
        password.encode('utf-8'), 
        usuario_encontrado['password'].encode('utf-8')):
        session["usuario"] = usuario_encontrado['correoElectronico']
        session["id_usuario"] = usuario_encontrado["idUsuarios"]
        flash("¡Bienvenido!", "success")
        return redirect(url_for("panel_principal"))
    else:
        flash("Usuario o contraseña incorrectos", "danger")
        return redirect(url_for("formulario_login"))

#insertar datos personal
@app.route("/registro_personal", methods=["GET"])
@login_requerido
def registro_personal():
        
    return render_template("registro_personal.html")

#Insertar
@app.route("/registro_personal", methods=["POST"])
def guardar_registro_personal():

    nombre = request.form["nombre"]
    tipoDocumento = request.form["tipoDocumento"]
    documento = int(request.form["documento"]) 
    genero = request.form["genero"]
    fechaNacimiento = request.form["fechaNacimiento"] or None
    edad = int(request.form["edad"]) or None
    telefono = int(request.form["telefono"]) or None
    direccion = request.form["direccion"] or None
    estadoCivil = request.form["estadoCivil"] or None
    bautizado = request.form["bautizado"] or None  
    fechaBautismo = request.form["fechaBautismo"] or None

    if documento <=0: 
        flash("El documento debe ser mayor que cero", "danger")
        return redirect(url_for("registro_personal"))

    if edad < 0 :
        flash ("La edad no puede ser negativa", "danger")
        return redirect(url_for ("registro_personal"))

    if telefono < 0: 
        flash ("El télefono no puede ser negativo", "danger")
        return redirect(url_for("registro_personal"))

    id_usuario = session["id_usuario"]

    try:
        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute("""
            INSERT INTO personas (
                nombre,
                tipoDocumento,
                documento,
                genero,
                fechaNacimiento,
                edad,
                telefono,
                direccion,
                estadoCivil,
                bautizado,
                fechaBautismo,
                idUsuarios
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            nombre,
            tipoDocumento,
            documento,
            genero,
            fechaNacimiento,
            edad,
            telefono,
            direccion,
            estadoCivil,
            bautizado,
            fechaBautismo,
            id_usuario
        ))

        conexion.commit()

        if cursor.rowcount > 0:
            flash("Registro de datos exitoso", "success")
        else:
            flash("No se realizó la inserción de datos", "danger")

    except Exception as e:
        flash(f"Error: {e}", "danger")

    finally:
        cursor.close()
        conexion.close()

    return redirect(url_for("personal"))

#Actualizar datos personal
@app.route("/editar/<int:id>", methods=["GET", "POST"])
@login_requerido
def editar_persona(id):
    
    conexion = conectar()
    cursor = conexion.cursor(dictionary=True)

    if request.method == "POST":
        nombre = request.form["nombre"]
        tipoDocumento = request.form["tipoDocumento"]
        documento = int(request.form["documento"]) 
        genero = request.form["genero"]
        fechaNacimiento = request.form["fechaNacimiento"] or None
        edad = int(request.form["edad"]) or None
        telefono = int(request.form["telefono"]) or None
        direccion = request.form["direccion"] or None
        estadoCivil = request.form["estadoCivil"] or None
        bautizado = request.form["bautizado"] or None
        fechaBautismo = request.form["fechaBautismo"] or None

        if documento <= 0: 
                flash("El documento debe ser mayor que cero", "danger")
                return redirect(url_for("editar_persona", id=id ))
        
        if edad < 0:
                flash ("La edad no puede ser negativa", "danger")
                return redirect(url_for ("editar_persona", id=id))
        
        if telefono < 0: 
                flash ("El télefono no puede ser negativo", "danger")
                return redirect(url_for("editar_persona", id=id))
        
        id_usuario = session["id_usuario"]

        sql = """
            UPDATE personas SET 
            nombre = %s,
            tipoDocumento = %s,
            documento = %s,
            genero = %s,
            fechaNacimiento = %s,
            edad = %s,
            telefono = %s,
            direccion = %s,
            estadoCivil = %s,
            bautizado = %s,
            fechaBautismo = %s
            WHERE idPersonas = %s
            AND idUsuarios =%s
        """
        cursor.execute(sql, (
            nombre,
            tipoDocumento,
            documento,
            genero,
            fechaNacimiento,
            edad,
            telefono,
            direccion,
            estadoCivil,
            bautizado,
            fechaBautismo,
            id,
            session ["id_usuario"]
        ) )

        conexion.commit()

        flash ("Datos actualizados correctamente", "success")

        cursor.close()
        conexion.close()

        return redirect(url_for("personal"))

    #peticion GET para buscar los datos actuales
    cursor.execute ("""
        SELECT * FROM personas
        WHERE idPersonas = %s
        AND idUsuarios = %s
    """, (id, session["id_usuario"])
        
    )
    persona = cursor.fetchone()
    cursor.close()
    conexion.close()

    if not persona:
        flash("Registro no encontrado", "danger")
        return redirect(url_for("personal"))

    return render_template("editar_persona.html", persona=persona)

#Eliminar datos personal

@app.route("/eliminar_persona/<int:id>")
@login_requerido
def eliminar_persona(id):
    
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        UPDATE personas
        SET eliminado = 1
        WHERE idPersonas = %s
        AND idUsuarios = %s
    """, (id, session["id_usuario"]))

    conexion.commit()

    cursor.close()
    conexion.close()

    flash("Registro eliminado", "success")

    return redirect(url_for("personal"))

#pantalla principal
@app.route("/home")
@login_requerido
def panel_principal():

    id_usuario = session["id_usuario"]

    # Obtener filtros seleccionados
    grupo_edad = request.args.get("grupo_edad", "")
    vereda = request.args.get("vereda", "").strip()

    # Clasificación por edades
    grupos = {
        "niños": (0, 12),
        "adolescentes": (13, 17),
        "jóvenes": (18, 36),
        "adultos": (37, 59),
        "mayores": (60, None)
    }

    # Condiciones iniciales
    condiciones = [
        "idUsuarios = %s",
        "eliminado = 0"
    ]

    parametros = [id_usuario]

    # Filtro por edad
    if grupo_edad in grupos:

        edad_min, edad_max = grupos[grupo_edad]

        condiciones.append("edad >= %s")
        parametros.append(edad_min)

        if edad_max is not None:
            condiciones.append("edad <= %s")
            parametros.append(edad_max)

    # Filtro por vereda
    if vereda:
        condiciones.append("p.idveredas = %s")
        parametros.append(vereda)

    where_sql = " AND ".join(condiciones)

    conexion = conectar()
    cursor = conexion.cursor(dictionary=True)

    try:
        # Obtener veredas disponibles del usuario
        cursor.execute("""
            SELECT DISTINCT
                v.idVeredas,
                v.veredas
            FROM personas AS p
            INNER JOIN veredas AS v ON p.idveredas = v.idVeredas
            WHERE idUsuarios = %s
              AND p.eliminado = 0
              AND v.veredas IS NOT NULL
              AND v.veredas <> ''
            ORDER BY v.veredas
        """, (id_usuario,))

        veredas = cursor.fetchall()

        # Consultar estadísticas filtradas
        sql = f"""
            SELECT
                COUNT(*) AS total_personas,

                COALESCE(
                    SUM(p.genero = 'femenino'), 0
                ) AS total_femenino,

                COALESCE(
                    SUM(p.genero = 'masculino'), 0
                ) AS total_masculino,

                COALESCE(
                    SUM(p.bautizado = 'si'), 0
                ) AS total_bautizados,

                COALESCE(
                    SUM(p.bautizado = 'no'), 0
                ) AS total_no_bautizados

            FROM personas AS p
            WHERE {where_sql}
        """

        cursor.execute(sql, tuple(parametros))
        estadisticas = cursor.fetchone()

    finally:
        cursor.close()
        conexion.close()

    return render_template(
        "home.html",

        total_personas=estadisticas["total_personas"],
        total_femenino=estadisticas["total_femenino"],
        total_masculino=estadisticas["total_masculino"],
        total_bautizados=estadisticas["total_bautizados"],
        total_no_bautizados=estadisticas["total_no_bautizados"],

        grupo_edad_seleccionado=grupo_edad,
        vereda_seleccionada=vereda,
        veredas=veredas
    )


#seccion personal
@app.route("/personal")
@login_requerido
def personal():
        
    buscar = request.args.get("buscar", "")

    conexion = conectar()
    cursor = conexion.cursor(dictionary=True)

    if buscar:
        sql = """
            SELECT * FROM personas
            WHERE idUsuarios = %s AND eliminado = 0 
            AND (
            nombre LIKE %s
            OR documento LIKE %s
            )
        """
        valor = f"%{buscar}%"
        cursor.execute(sql, (session["id_usuario"], valor, valor))   
    else:
        cursor.execute(
            """
            SELECT * FROM personas
            WHERE idUsuarios = %s
            AND eliminado = 0
            """, (session["id_usuario"],)
        )

        
    personas = cursor.fetchall()

    cursor.close()
    conexion.close()
    

    return render_template("personal.html", personas=personas, buscar=buscar)

#seccion estado personal
@app.route("/estado_personal")
@login_requerido
def estado_personal():

    
    conexion = conectar()
    cursor = conexion.cursor(dictionary=True)

    cursor.execute(
        """
         SELECT
        p.idPersonas,
        p.nombre,
        p.documento,
        ep.estado
    FROM personas p
    LEFT JOIN estadopersona ep
        ON p.idestadoPersona = ep.idestadoPersona
    WHERE p.idUsuarios = %s
    AND p.eliminado = 0
""", (session["id_usuario"],))    

    personas = cursor.fetchall()
    cursor.close()
    conexion.close()

    
    return render_template("estado_personal.html", personas=personas)

#editar estado personal
@app.route("/editar_estado/<int:id>", methods= ["GET", "POST"])
@login_requerido
def editar_estado(id):
    
    conexion = conectar()
    cursor = conexion.cursor(dictionary=True)

    if request.method == "POST":
        nuevo_estado = request.form["estadopersona_idestadoPersona"]

        cursor.execute(
            """
            UPDATE personas
            SET idestadoPersona = %s
            WHERE idPersonas = %s
            AND idUsuarios = %s
        """, (nuevo_estado,
              id,
              session["id_usuario"])
        )

        conexion.commit()
        flash("Estado actualizado correctamente", "success")
        cursor.close()
        conexion.close()
        return redirect(url_for("estado_personal"))

    cursor.execute(
        """
        SELECT * FROM estadopersona
    
    """
    )
    estados = cursor.fetchall()
    cursor.close()
    conexion.close()
    return render_template(
        "editar_estado.html", estados=estados, id= id
    )

#seccion veredas
@app.route("/veredas")
@login_requerido
def veredas():

    
    conexion = conectar()
    cursor = conexion.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT
        p.idPersonas,
        p.nombre,
        p.documento,
        v.veredas
        FROM personas p
        LEFT JOIN veredas v
        ON p.idveredas = v.idveredas
        WHERE p.idUsuarios = %s
        AND p.eliminado = 0
        """, (session["id_usuario"],)
    )

    personas = cursor.fetchall()
    cursor.close()
    conexion.close()
    
    return render_template("veredas.html", personas=personas)

#editar veredas
@app.route("/editar_veredas/<int:id>", methods=["GET", "POST"])
@login_requerido
def editar_veredas(id):

    
    conexion = conectar()
    cursor = conexion.cursor(dictionary=True)

    if request.method == "POST":

        vereda = request.form["veredas_idVeredas"]

        cursor.execute(
            """
            UPDATE personas
            SET idVeredas = %s
            WHERE idPersonas = %s
            AND idUsuarios = %s
            """,
            (vereda, 
             id,
               session["id_usuario"]))

        conexion.commit()
        flash("Vereda actualizada correctamente", "success")
        cursor.close()
        conexion.close()
        return redirect(url_for("veredas"))

    cursor.execute("""
    SELECT * FROM veredas
""")

    
    veredas = cursor.fetchall()
    cursor.close()
    conexion.close()

    return render_template(
        "editar_veredas.html",
        veredas=veredas,
        id=id
    )

#seccion familias
@app.route("/familias")
@login_requerido
def familias():

    
    conexion = conectar()
    cursor = conexion.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT
        p.idPersonas,
        p.nombre,
        p.documento,
        f.familia
        FROM personas p
        LEFT JOIN familias f
        ON p.idfamilias = f.idfamilias
        WHERE p.idUsuarios = %s
        AND p.eliminado = 0
        """, (session["id_usuario"],)
    )

    personas = cursor.fetchall()
    cursor.close()
    conexion.close()
    
    return render_template("familias.html", personas=personas)

#editar familias
@app.route("/editar_familias/<int:id>", methods=["GET", "POST"])
@login_requerido
def editar_familias(id):
    
    conexion = conectar()
    cursor = conexion.cursor(dictionary=True)

    if request.method == "POST":

        apellido_familia = request.form["familia"].strip()

        
        cursor.execute(
            """
            SELECT idfamilias
            FROM familias
            WHERE familia = %s
            """,
            (apellido_familia,)
        )

        familia = cursor.fetchone()

        
        if familia is None:

            cursor.execute(
                """
                INSERT INTO familias (familia)
                VALUES (%s)
                """,
                (apellido_familia,)
            )

            conexion.commit()

            idfamilia = cursor.lastrowid

        else:

            idfamilia = familia["idfamilias"]

        cursor.execute(
            """
            UPDATE personas
            SET idfamilias = %s
            WHERE idPersonas = %s
            AND idUsuarios = %s
            """,
            (idfamilia, id, session["id_usuario"])
        )

        conexion.commit()

        cursor.close()
        conexion.close()

        flash("Grupo familiar actualizado correctamente", "success")

        return redirect(url_for("familias"))

    
    cursor.execute(
        """
        SELECT *
        FROM personas
        WHERE idPersonas = %s
        AND idUsuarios = %s
        """,
        (id, session["id_usuario"])
    )

    persona = cursor.fetchone()

    cursor.close()
    conexion.close()

    return render_template(
        "editar_familias.html",
        persona=persona
    )

#recuperar contraseñe
@app.route("/recuperar_password", methods=["GET", "POST"])
def recuperar_password():

    if request.method == "POST":

        correo = request.form["correoElectronico"]
        nueva_password = request.form["password"]

        conexion = conectar()
        cursor = conexion.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM usuarios WHERE correoElectronico = %s",
            (correo,)
        )

        usuario = cursor.fetchone()

        if usuario:

            password_hash = bcrypt.hashpw(
                nueva_password.encode("utf-8"),
                bcrypt.gensalt()
            ).decode("utf-8")

            cursor.execute(
                """
                UPDATE usuarios
                SET password = %s
                WHERE correoElectronico = %s
                """,
                (password_hash, correo)
            )

            conexion.commit()

            flash("Contraseña actualizada correctamente", "success")

            cursor.close()
            conexion.close()

            return redirect(url_for("formulario_login"))

        flash("Correo no registrado", "danger")

        cursor.close()
        conexion.close()

    return render_template("recuperar_password.html")

@app.route("/cerrar_sesion")
@login_requerido
def cerrar_sesion():

    session.clear()

    flash("Sesión cerrada correctamente", "success")

    return redirect(url_for("formulario_login"))


if __name__ == "__main__":
    app.run()