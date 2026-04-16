from app import app
from database import db
from models import Carro

with app.app_context():  # necessário para acessar o banco do Flask
    # lista de carros de teste
    carros = [
        Carro(
            marca="Toyota",
            modelo="Corolla",
            ano=2020,
            preco_diaria=100.0,
            disponivel=True,
            dono_id=None,
            image="images/1.png",
            categoria="Sedan",
            transmissao="Automático",
            tipo="Urbano",
            capacidade=5
        ),
        Carro(
            marca="Chevrolet",
            modelo="Cruze",
            ano=2018,
            preco_diaria=40.0,
            disponivel=True,
            dono_id=None,
            image="images/4.jpg",
            categoria="Sedan",
            transmissao="Manual",
            tipo="Urbano",
            capacidade=5
        ),
        Carro(
            marca="Honda",
            modelo="Civic",
            ano=2021,
            preco_diaria=55.0,
            disponivel=True,
            dono_id=None,  
            image="images/2.jpg",
            categoria="Sedan",
            transmissao="Automático",
            tipo="Urbano",
            capacidade=5
        ),
        Carro(
            marca="Mercedes-Benz",
            modelo="AMG GT",
            ano=2016,
            preco_diaria=350.0,
            disponivel=True,
            dono_id=None,
            image="images/Mercedes.jpg",
            categoria="Esportivo / Coupé",
            transmissao="Automático",
            tipo="Urbano",
            capacidade=2
        ),
        Carro(
            marca="Volkswagen",
            modelo="Transporter",
            ano=2025,
            preco_diaria=220.0,
            disponivel=True,
            dono_id=None,
            image="images/02.jpg",
            categoria="Van/Familiar",
            transmissao="Manual",
            tipo="Urbano",
            capacidade=9

        )
    ]

    # adiciona todos os carros no banco
    db.session.add_all(carros)
    db.session.commit()

    print("✅ Carros inseridos com sucesso!")
