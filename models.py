from database import db
from flask_login import UserMixin
from datetime import datetime


class Usuario(UserMixin, db.Model):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(30), unique=True)
    senha = db.Column(db.String())
    categoria = db.Column(db.String(20), nullable=False)

class Carro(db.Model):
    __tablename__ = 'carros'
    id = db.Column(db.Integer, primary_key=True)
    marca = db.Column(db.String(100), nullable=False)
    modelo = db.Column(db.String(100), nullable=False)
    ano = db.Column(db.Integer, nullable=False)
    preco_diaria = db.Column(db.Float, nullable=False)
    disponivel = db.Column(db.Boolean, default=True)
    dono_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=True)
    image = db.Column(db.String(200), nullable=True)
    categoria = db.Column(db.String(100), nullable=False)
    transmissao = db.Column(db.String(100), nullable=False)
    tipo = db.Column(db.String(100), nullable=False)
    capacidade = db.Column(db.Integer, nullable=False)

class Reserva(db.Model):
    __tablename__ = 'reservas'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    carro_id = db.Column(db.Integer, db.ForeignKey('carros.id'), nullable=False)
    data_inicio = db.Column(db.Date, nullable=False)
    data_fim = db.Column(db.Date, nullable=False)
    total = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='confirmada')
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)

    usuario = db.relationship('Usuario', backref='reservas')
    carro = db.relationship('Carro', backref='reservas')