from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "cambiame_por_una_clave_segura"

base_style = """
* { box-sizing: border-box; }
body { margin: 0; min-height: 100vh; background: #090909; color: #eee; font-family: Inter, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }
header { display: flex; justify-content: space-between; align-items: center; gap: 20px; padding: 20px 40px; background: rgba(0, 0, 0, 0.95); position: sticky; top: 0; z-index: 10; border-bottom: 1px solid #111; }
.logo { font-size: 22px; font-weight: 800; letter-spacing: -0.02em; color: #00bfff; }
.nav-links { display: flex; flex-wrap: wrap; gap: 14px; align-items: center; }
.nav-links a { color: #dde1e7; text-decoration: none; font-size: 14px; transition: color 0.2s ease; }
.nav-links a:hover { color: #fff; }
.nav-btn { border-radius: 999px; padding: 10px 18px; text-decoration: none; font-weight: 700; transition: background 0.2s ease, color 0.2s ease, border 0.2s ease; }
.nav-btn.outline { border: 1px solid rgba(0, 191, 255, 0.28); background: transparent; color: #00bfff; }
.nav-btn:not(.outline) { background: #00bfff; color: #000; }
footer { padding: 22px 24px; text-align: center; color: #777; font-size: 13px; }
button, input, textarea { font: inherit; }
input, button { outline: none; }
@media (max-width: 880px) { header { flex-direction: column; align-items: flex-start; } .nav-links { width: 100%; justify-content: flex-start; } }
"""

usuarios = {}
intentos_login = {}


@app.route("/")
def index():
    usuario_activo = session.get("usuario")
    return render_template("index.html", base_style=base_style, page="home", usuario_activo=usuario_activo)


@app.route("/registro", methods=["GET", "POST"])
def registro():
    usuario_activo = session.get("usuario")
    mensaje = ""
    ok = False
    if request.method == "POST":
        nombre = request.form["nombre"].strip()
        usuario = request.form["usuario"].strip()
        password = request.form["password"]
        password2 = request.form["password2"]

        if not nombre or not usuario or not password:
            mensaje = "Todos los campos son obligatorios."
        elif len(password) < 4:
            mensaje = "La contraseña debe tener al menos 4 caracteres."
        elif password != password2:
            mensaje = "Las contraseñas no coinciden."
        elif usuario in usuarios:
            mensaje = "Ese usuario ya existe. Elige otro."
        else:
            usuarios[usuario] = {"nombre": nombre, "password": password}
            ok = True
            mensaje = "¡Cuenta creada! Ahora puedes iniciar sesión."

    return render_template("index.html", base_style=base_style, page="registro", usuario_activo=usuario_activo, mensaje=mensaje, ok=ok)


@app.route("/login", methods=["GET", "POST"])
def login():
    usuario_activo = session.get("usuario")
    ip = request.remote_addr or "unknown"
    if ip not in intentos_login:
        intentos_login[ip] = 0

    mensaje = ""
    restantes = 3 - intentos_login[ip]

    if intentos_login[ip] >= 3:
        return redirect(url_for("bloqueado"))

    if request.method == "POST":
        usuario = request.form["usuario"].strip()
        password = request.form["password"]

        if usuario in usuarios and usuarios[usuario]["password"] == password:
            session["usuario"] = usuario
            session["nombre"] = usuarios[usuario]["nombre"]
            intentos_login[ip] = 0
            return redirect(url_for("dashboard"))
        else:
            intentos_login[ip] += 1
            restantes = 3 - intentos_login[ip]
            mensaje = "Usuario o contraseña incorrectos."
            if intentos_login[ip] >= 3:
                return redirect(url_for("bloqueado"))

    return render_template("index.html", base_style=base_style, page="login", usuario_activo=usuario_activo, mensaje=mensaje, restantes=restantes)


@app.route("/dashboard")
def dashboard():
    if "usuario" not in session:
        return redirect(url_for("login"))
    usuario = session["usuario"]
    nombre = session["nombre"]
    inicial = nombre[0].upper() if nombre else "U"
    return render_template("index.html", base_style=base_style, page="dashboard", usuario_activo=usuario, nombre=nombre, inicial=inicial)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/bloqueado")
def bloqueado():
    usuario_activo = session.get("usuario")
    return render_template("index.html", base_style=base_style, page="bloqueado", usuario_activo=usuario_activo)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)

