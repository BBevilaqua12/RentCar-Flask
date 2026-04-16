from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, login_required, logout_user, current_user, UserMixin
from database import db
from models import Usuario, Carro, Reserva
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import sqlalchemy # Importante para capturar erros de BD



app = Flask(__name__, static_folder='static')
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///database.db"
app.secret_key = 'bruno'
db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'

def limite_categoria(categoria):
    if categoria ==  "gold":
        return 600
    elif categoria == "silver":
        return 250
    else:
        return 50

def emoji_categoria(categoria):
    """Retorna o emoji baseado na categoria"""
    emojis = {
        "gold": "🥇",
        "silver": "🥈",
        "economico": "🥉",
        "bronze": "🥉"
    }
    return emojis.get(categoria, "")

@login_manager.user_loader
def user_loader(id):
    return db.session.query(Usuario).filter_by(id=id).first()


@app.route('/login', methods=['GET', 'POST'])
def login():
    mensagem = None

    if request.method == 'POST':
        nome = request.form.get('nameForm')
        senha = request.form.get('senhaForm')

        user = db.session.query(Usuario).filter_by(nome=nome).first()

        if user and check_password_hash(user.senha, senha):
            login_user(user)
            return redirect(url_for('home'))
        else:
            mensagem = 'Nome ou senha incorretos.'

    return render_template('login.html', mensagem=mensagem)


@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('home'))



@app.route('/')
def index():
    return redirect(url_for('registrar'))


@app.route('/registrar', methods=['GET', 'POST'])
def registrar():
    # Se já está logado, redireciona para home
    if current_user.is_authenticated:
        return redirect(url_for('home'))

    if request.method == 'GET':
        return render_template('registrar.html')

    elif request.method == 'POST':
        nome = request.form['nomeForm']
        senha = request.form['senhaForm']
        categoria = request.form['categoriaForm']

        novo_usuario = Usuario(nome=nome, senha=generate_password_hash(senha), categoria=categoria)
        db.session.add(novo_usuario)
        db.session.commit()

        login_user(novo_usuario)
        return redirect(url_for('home'))


@app.route('/home')
def home():
    return render_template('home.html')


@app.route('/carros')
def view_cars():
    categoria = request.args.get("categoria")
    transmissao = request.args.get("transmissao")
    tipo = request.args.get("tipo")
    pessoas = request.args.get("pessoas")
    preco_min = request.args.get("preco_min")
    preco_max = request.args.get("preco_max")

    # COMEÇA COM A QUERY - SEM FILTRO DE PREÇO/CATEGORIA DO UTILIZADOR
    carros = Carro.query.filter(
        Carro.disponivel == True
    )

    # FILTROS
    if categoria:
        carros = carros.filter_by(categoria=categoria)

    if transmissao:
        carros = carros.filter_by(transmissao=transmissao)

    if tipo:
        carros = carros.filter_by(tipo=tipo)

    if pessoas:
        if pessoas == "1-4":
            carros = carros.filter(Carro.capacidade <= 4)
        elif pessoas == "5-6":
            carros = carros.filter(Carro.capacidade >= 5, Carro.capacidade <= 6)
        else:
            carros = carros.filter(Carro.capacidade >= 7)

    if preco_min:
        carros = carros.filter(Carro.preco_diaria >= float(preco_min))

    if preco_max:
        carros = carros.filter(Carro.preco_diaria <= float(preco_max))

    carros = carros.all()

    return render_template("carros.html", carros=carros)


@app.route('/reservas', methods=['GET', 'POST'])
@login_required
def reservas():
    carros = Carro.query.filter_by(disponivel=True).all()

    if request.method == 'POST':
        carro_id = request.form.get('car_id')
        data_inicio = request.form.get('rental_date')
        data_fim = request.form.get('return_date')

        # Validação: campos obrigatorios
        if not data_inicio or not data_fim:
            flash("Por favor, preencha a data de início e a data de devolução.", "error")
            return render_template('reservas.html', carros=carros)

        # Converte datas
        try:
            data_inicio = datetime.strptime(data_inicio, "%Y-%m-%d").date()
            data_fim = datetime.strptime(data_fim, "%Y-%m-%d").date()
        except ValueError:
            flash("Formato de data inválido. Use AAAA-MM-DD.", "error")
            return render_template('reservas.html', carros=carros)

        # Validação simples
        if data_fim <= data_inicio:
            flash("Data de devolução deve ser depois da data de início.", "error")
            return render_template('reservas.html', carros=carros)

        # Busca o carro
        carro = Carro.query.get(carro_id)
        if not carro or not carro.disponivel:
            flash("Carro não disponível.", "error")
            return render_template('reservas.html', cars=carros)

        # Calcula total 
        dias = (data_fim - data_inicio).days
        total = carro.preco_diaria * dias

        # Cria a reserva
        reserva = Reserva(
            user_id=current_user.id,
            carro_id=carro.id,
            data_inicio=data_inicio,
            data_fim=data_fim,
            total=total,
            status='aguardando_pagamento'
        )
        db.session.add(reserva)

        # Atualiza disponibilidade
        carro.disponivel = False
        db.session.commit()

        return redirect(url_for('pagamento', reserva_id=reserva.id))

    # GET → mostrar o formulário de reserva
    return render_template('reservas.html', cars=carros)


@app.route('/fazer_reserva/<int:carro_id>', methods=['POST'])
@login_required
def fazer_reserva(carro_id):
    """Rota para fazer reserva com verificação de categoria"""
    carro = Carro.query.get_or_404(carro_id)

    try:
        # Verificação de categoria ANTES de criar a reserva
        limite = limite_categoria(current_user.categoria)

        if carro.preco_diaria > limite:
            flash(
                f"O seu plano {current_user.categoria.upper()} só permite alugar carros até {limite}€/dia. "
                f"Faça upgrade para alugar este veículo!",
                "warning"
            )
            return redirect(url_for('detalhes_carro', id=carro_id))

        # Tenta converter as datas - Aqui é onde o utilizador costuma errar
        data_inicio = datetime.strptime(request.form['data_inicio'], "%Y-%m-%d").date()
        data_fim = datetime.strptime(request.form['data_fim'], "%Y-%m-%d").date()

        if data_fim <= data_inicio:
            flash("A data de entrega deve ser posterior à data de levantamento.", "warning")
            return redirect(url_for('detalhes_carro', id=carro_id))

        # Cálculo do total
        dias = (data_fim - data_inicio).days
        total_pagar = dias * carro.preco_diaria

        nova_reserva = Reserva(
            user_id=current_user.id,
            carro_id=carro.id,
            data_inicio=data_inicio,
            data_fim=data_fim,
            total=total_pagar,
            status="Pendente"
        )

        db.session.add(nova_reserva)
        db.session.commit()  # O ponto mais crítico para erro de BD

        flash("Reserva solicitada com sucesso!", "success")
        return redirect(url_for('minhas_reservas'))

    except ValueError:
        # Se o formato da data vier errado (ex: 31/02/2024)
        flash("Erro no formato das datas. Por favor, use o calendário.", "danger")
        return redirect(url_for('detalhes_carro', id=carro_id))

    except sqlalchemy.exc.SQLAlchemyError:
        # Se a base de dados estiver bloqueada ou offline
        db.session.rollback()  # Anula a tentativa para não corromper o banco
        flash("Erro interno ao salvar reserva. Tente novamente mais tarde.", "danger")
        return redirect(url_for('view_cars'))


@app.route('/carros/<int:id>')
@login_required
def detalhes_carro(id):
    carro = Carro.query.get_or_404(id)
    limite = limite_categoria(current_user.categoria)

    if carro.preco_diaria > limite:
        flash(
            f"Este carro (€{carro.preco_diaria}/dia) não está disponível para o seu plano {current_user.categoria.upper()}. "
            f"Seu limite é €{limite}/dia. Faça upgrade para alugar este veículo!",
            "danger"
        )
        return redirect(url_for('view_cars'))

    return render_template("detalhes_carro.html", carro=carro)

@app.route('/minhas_reservas')
@login_required
def minhas_reservas():
    # Pega todas as reservas do usuario logado
    reservas = Reserva.query.filter_by(user_id=current_user.id).all()
    
    return render_template('minhas_reservas.html', reservas=reservas)

@app.route('/cancelar_reserva/<int:reserva_id>', methods=['POST'])
@login_required
def cancelar_reserva(reserva_id):
    reserva = Reserva.query.get_or_404(reserva_id)

    # Impede que um usuario cancele reserva de outro
    if reserva.user_id != current_user.id:
        flash("Você não pode cancelar essa reserva.", "danger")
        return redirect(url_for('minhas_reservas'))
     
    reserva.carro.disponivel = True

    # Remove a reserva do banco
    db.session.delete(reserva)
    db.session.commit()

    flash("Reserva cancelada com sucesso!", "success")
    return redirect(url_for('minhas_reservas'))

@app.route('/pagamento/<int:reserva_id>')
@login_required
def pagamento(reserva_id):
    reserva = Reserva.query.get_or_404(reserva_id)

    if reserva.user_id != current_user.id:
        flash("Não podes pagar por reservas que não são tuas.", "danger")
        return redirect(url_for('home'))
    
    return render_template("pagamento.html", reserva=reserva)

@app.route('/confirmar_pagamento', methods=['POST'])
@login_required
def confirmar_pagamento():
    reserva_id = request.form.get("reserva_id")
    reserva = Reserva.query.get_or_404(reserva_id)

    reserva.status = "confirmada"
    reserva.carro.disponivel = False

    db.session.commit()

    flash("Pagamento efetuado! Reserva confirmada.", "success")
    return redirect(url_for("minhas_reservas"))

@app.route('/editar_reserva/<int:reserva_id>', methods=['GET', 'POST'])
@login_required
def editar_reserva(reserva_id):
    reserva = Reserva.query.get_or_404(reserva_id)


    if reserva.user_id != current_user.id:
        flash("Você não pode editar esta reserva.", "danger")
        return redirect(url_for('minhas_reservas'))

    if request.method == 'POST':
        nova_inicio = datetime.strptime(request.form['data_inicio'], "%Y-%m-%d").date()
        nova_fim = datetime.strptime(request.form['data_fim'], "%Y-%m-%d").date()

        if nova_fim <= nova_inicio:
            flash("A data final deve ser depois da inicial.", "danger")
            return redirect(url_for('editar_reserva', reserva_id=reserva.id))

        dias = (nova_fim - nova_inicio).days
        reserva.data_inicio = nova_inicio
        reserva.data_fim = nova_fim
        reserva.total = dias * reserva.carro.preco_diaria

        db.session.commit()
        flash("Reserva atualizada!", "success")
        return redirect(url_for('minhas_reservas'))

    return render_template("editar_reserva.html", reserva=reserva)


@app.template_filter('escapejs')
def escapejs_filter(s):
    return json.dumps(s)

@app.template_filter('emoji_categoria')
def emoji_categoria_filter(categoria):
    """Filtro Jinja para retornar emoji da categoria"""
    return emoji_categoria(categoria)


# ========================================
# HISTÓRICO DE BACKUP - VERSÕES ANTERIORES
# ========================================

# @app.route('/carros/<int:id>')
# @login_required
# def detalhes_carro_v1(id):
#     """Versão anterior sem verificação de categoria"""
#     carro = Carro.query.get_or_404(id)
#     return render_template("detalhes_carro.html", carro=carro)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, extra_files=['templates/', 'static/'])