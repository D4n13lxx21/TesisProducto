from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from datetime import datetime
import pandas as pd
import os
from fpdf import FPDF
from models import db, Usuario, Producto, Venta, ItemVenta, inicializar_bd

# ===========================
# CONFIGURACIÓN GENERAL
# ===========================
app = Flask(__name__)
app.secret_key = 'clave_secreta_super_segura'
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:17095351@localhost/inventario'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Carpeta para guardar imágenes de productos
UPLOAD_FOLDER = os.path.join('static', 'img', 'productos')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Inicializar DB
db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'


@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))


# ===========================
# CONTEXT PROCESSOR
# ===========================
@app.context_processor
def inject_datetime():
    return {'datetime': datetime}


# ===========================
# LOGIN / LOGOUT
# ===========================
@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        usuario = Usuario.query.filter_by(username=username).first()
        if usuario and usuario.check_password(password):
            login_user(usuario)
            flash(f'Bienvenido, {usuario.username}', 'success')
            return redirect(url_for('dashboard'))
        flash('Usuario o contraseña incorrectos', 'danger')
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Has cerrado sesión correctamente.', 'info')
    return redirect(url_for('login'))


# ===========================
# DASHBOARD
# ===========================
@app.route('/dashboard')
@login_required
def dashboard():
    total_productos = Producto.query.count()
    total_ventas = Venta.query.count()
    total_ingresos = db.session.query(db.func.sum(Venta.total)).scalar() or 0
    ultimas_ventas = Venta.query.order_by(Venta.fecha.desc()).limit(5).all()
    bajo_stock = Producto.query.filter(Producto.stock < 5).all()
    return render_template(
        'dashboard.html',
        total_productos=total_productos,
        total_ventas=total_ventas,
        total_ingresos=total_ingresos,
        ultimas_ventas=ultimas_ventas,
        bajo_stock=bajo_stock
    )


# ===========================
# PRODUCTOS
# ===========================
@app.route('/productos')
@login_required
def productos():
    productos = Producto.query.all()
    return render_template('productos.html', productos=productos)


@app.route('/productos/nuevo', methods=['GET', 'POST'])
@login_required
def nuevo_producto():
    if request.method == 'POST':
        nombre = request.form['nombre']
        categoria = request.form['categoria']
        otra_categoria = request.form.get('otra_categoria')
        descripcion = request.form['descripcion']
        precio = float(request.form['precio'])
        stock = int(request.form['stock'])

        if categoria == 'Otro' and otra_categoria:
            categoria = otra_categoria

        imagen = request.files.get('imagen')
        imagen_nombre = None
        if imagen and imagen.filename != '':
            imagen_nombre = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{imagen.filename}"
            ruta_imagen = os.path.join(app.config['UPLOAD_FOLDER'], imagen_nombre)
            imagen.save(ruta_imagen)

        nuevo = Producto(
            nombre=nombre,
            categoria=categoria,
            descripcion=descripcion,
            precio=precio,
            stock=stock,
            imagen=imagen_nombre
        )
        db.session.add(nuevo)
        db.session.commit()
        flash('✅ Producto agregado exitosamente.', 'success')
        return redirect(url_for('productos'))

    return render_template('nuevo_producto.html')


@app.route('/productos/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar_producto(id):
    producto = Producto.query.get_or_404(id)
    if request.method == 'POST':
        producto.nombre = request.form['nombre']
        categoria = request.form['categoria']
        if categoria == 'Otro' and request.form.get('otra_categoria'):
            categoria = request.form.get('otra_categoria')
        producto.categoria = categoria
        producto.descripcion = request.form['descripcion']
        producto.precio = float(request.form['precio'])
        producto.stock = int(request.form['stock'])

        imagen = request.files.get('imagen')
        if imagen and imagen.filename != '':
            imagen_nombre = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{imagen.filename}"
            ruta_imagen = os.path.join(app.config['UPLOAD_FOLDER'], imagen_nombre)
            imagen.save(ruta_imagen)
            producto.imagen = imagen_nombre

        db.session.commit()
        flash('✅ Producto actualizado.', 'success')
        return redirect(url_for('productos'))
    return render_template('editar_producto.html', producto=producto)


@app.route('/productos/eliminar/<int:id>', methods=['POST', 'GET'])
@login_required
def eliminar_producto(id):
    producto = Producto.query.get_or_404(id)
    db.session.delete(producto)
    db.session.commit()
    flash('🗑️ Producto eliminado.', 'info')
    return redirect(url_for('productos'))


# ===========================
# USUARIOS
# ===========================
@app.route('/usuarios')
@login_required
def usuarios():
    usuarios = Usuario.query.all()
    return render_template('usuarios.html', usuarios=usuarios)


@app.route('/usuarios/nuevo', methods=['GET', 'POST'])
@login_required
def nuevo_usuario():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        rol = request.form['rol']

        user = Usuario(username=username, role=rol)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash('✅ Usuario agregado exitosamente.', 'success')
        return redirect(url_for('usuarios'))

    return render_template('nuevo_usuario.html')


@app.route('/usuarios/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar_usuario(id):
    usuario = Usuario.query.get_or_404(id)
    if request.method == 'POST':
        usuario.username = request.form['username']
        usuario.role = request.form['rol']
        if request.form['password']:
            usuario.set_password(request.form['password'])
        db.session.commit()
        flash('✅ Usuario actualizado.', 'success')
        return redirect(url_for('usuarios'))
    return render_template('editar_usuario.html', usuario=usuario)


@app.route('/usuarios/eliminar/<int:id>', methods=['POST'])
@login_required
def eliminar_usuario(id):
    usuario = Usuario.query.get_or_404(id)
    db.session.delete(usuario)
    db.session.commit()
    flash('🗑️ Usuario eliminado.', 'info')
    return redirect(url_for('usuarios'))


# ===========================
# VENTAS
# ===========================
@app.route('/ventas')
@login_required
def ventas():
    ventas = Venta.query.order_by(Venta.fecha.desc()).all()
    return render_template('ventas.html', ventas=ventas)


@app.route('/ventas/agregar', methods=['GET', 'POST'])
@login_required
def agregar_venta():
    productos = Producto.query.all()
    if request.method == 'POST':
        producto_id = int(request.form['producto_id'])
        cantidad = int(request.form['cantidad'])
        producto = Producto.query.get(producto_id)
        if producto and producto.stock >= cantidad:
            subtotal = producto.precio * cantidad
            nueva_venta = Venta(fecha=datetime.now(), total=subtotal, usuario_id=current_user.id)
            db.session.add(nueva_venta)
            db.session.commit()
            item = ItemVenta(venta_id=nueva_venta.id, producto_id=producto.id, cantidad=cantidad, subtotal=subtotal)
            producto.stock -= cantidad
            db.session.add(item)
            db.session.commit()
            flash('💰 Venta registrada correctamente', 'success')
            return redirect(url_for('ventas'))
        else:
            flash('Stock insuficiente', 'danger')
    return render_template('venta_form.html', productos=productos)


# ===========================
# REPORTES PDF / EXCEL
# ===========================
@app.route('/reportes')
@login_required
def reportes():
    return render_template('reportes.html')


def generar_pdf(nombre_archivo, titulo, lineas):
    pdf = FPDF(orientation='P', unit='mm', format='A4')
    pdf.add_page()
    
    # Fuente interna de FPDF (Arial)
    pdf.set_font('Arial', 'B', 16)
    
    # Logo
    pdf.image('static/img/logo_empresa.png', x=10, y=8, w=33)
    
    # Título
    pdf.cell(0, 10, titulo, ln=True, align='C')
    pdf.ln(10)
    
    # Datos del usuario y fecha
    pdf.set_font('Arial', '', 12)
    pdf.cell(0, 10, f"Generado por: {current_user.username}", ln=True)
    pdf.cell(0, 10, f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", ln=True)
    pdf.ln(5)
    
    # Contenido
    pdf.set_font('Arial', '', 11)
    for l in lineas:
        pdf.cell(0, 8, l, ln=True)
    
    pdf.output(nombre_archivo)
    return nombre_archivo


@app.route('/reporte_pdf')
@login_required
def reporte_pdf():
    ventas = Venta.query.all()
    lineas = [f"Venta #{v.id} | Total: S/ {v.total:.2f} | Fecha: {v.fecha.strftime('%d/%m/%Y %H:%M')}" for v in ventas]
    archivo = f"reporte_ventas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    generar_pdf(archivo, "MegaNegocios Innova - Ventas", lineas)
    return send_file(archivo, as_attachment=True)


@app.route('/reporte_productos_pdf')
@login_required
def reporte_productos_pdf():
    productos = Producto.query.all()
    lineas = [f"{p.id} | {p.nombre} | {p.categoria} | Precio: S/ {p.precio:.2f} | Stock: {p.stock}" for p in productos]
    archivo = f"reporte_productos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    generar_pdf(archivo, "MegaNegocios Innova - Productos", lineas)
    return send_file(archivo, as_attachment=True)


@app.route('/reporte_excel')
@login_required
def reporte_excel():
    ventas = Venta.query.all()
    datos = [
        {"ID": v.id, "Fecha": v.fecha.strftime("%d/%m/%Y %H:%M"), "Total": v.total, "Usuario": v.usuario.username if v.usuario else "N/A"}
        for v in ventas
    ]
    df = pd.DataFrame(datos)
    archivo_excel = f"reporte_ventas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    df.to_excel(archivo_excel, index=False, engine="xlsxwriter")
    return send_file(archivo_excel, as_attachment=True)


@app.route('/reporte_productos_excel')
@login_required
def reporte_productos_excel():
    productos = Producto.query.all()
    datos = [
        {"ID": p.id, "Nombre": p.nombre, "Categoría": p.categoria, "Precio": p.precio, "Stock": p.stock}
        for p in productos
    ]
    df = pd.DataFrame(datos)
    archivo_excel = f"reporte_productos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    df.to_excel(archivo_excel, index=False, engine="xlsxwriter")
    return send_file(archivo_excel, as_attachment=True)


# ===========================
# INICIO DE APP
# ===========================
if __name__ == '__main__':
    inicializar_bd(app)
    app.run(debug=True)
