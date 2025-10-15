from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

# -----------------------------
# MODELO DE USUARIO
# -----------------------------
class Usuario(UserMixin, db.Model):
    __tablename__ = 'usuario'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default="Empleado")  # rol: Administrador, Vendedor, Empleado

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


# -----------------------------
# MODELO DE PRODUCTO
# -----------------------------
class Producto(db.Model):
    __tablename__ = 'producto'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    categoria = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.Text)
    precio = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, nullable=False)
    imagen = db.Column(db.String(255))


# -----------------------------
# MODELO DE VENTA
# -----------------------------
class Venta(db.Model):
    __tablename__ = 'venta'
    id = db.Column(db.Integer, primary_key=True)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    total = db.Column(db.Float, nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    usuario = db.relationship('Usuario', backref=db.backref('ventas', lazy=True))


# -----------------------------
# MODELO DE ITEM_VENTA
# -----------------------------
class ItemVenta(db.Model):
    __tablename__ = 'item_venta'
    id = db.Column(db.Integer, primary_key=True)
    venta_id = db.Column(db.Integer, db.ForeignKey('venta.id'), nullable=False)
    producto_id = db.Column(db.Integer, db.ForeignKey('producto.id'), nullable=False)
    cantidad = db.Column(db.Integer, nullable=False)
    subtotal = db.Column(db.Float, nullable=False)
    venta = db.relationship('Venta', backref=db.backref('items', lazy=True))
    producto = db.relationship('Producto')


# -----------------------------
# INICIALIZACIÓN DE BD
# -----------------------------
def inicializar_bd(app):
    with app.app_context():
        db.create_all()
        # Crear usuario admin por defecto
        if not Usuario.query.filter_by(username='admin').first():
            admin = Usuario(username='admin', role='Administrador')
            admin.set_password('280104')  # contraseña por defecto
            db.session.add(admin)
            db.session.commit()
