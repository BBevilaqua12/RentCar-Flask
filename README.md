# 🏎️ RentCar System: Business Logic & Security Edition

Este projeto nasceu da necessidade de encontrar exemplos de projetos de final de curso que fossem além do simples "CRUD". Se chegaste aqui, é porque procuras algo que simule um cenário real de negócio com **segurança de dados** e **hierarquia de utilizadores**.

### 🌟 O que torna este projeto diferente?
Muitos tutoriais ignoram a segurança. Neste repositório, focamos em dois pilares valorizados no mercado:
1. **Segurança de Senhas:** Implementação de hashing via `Werkzeug.security`. Nenhuma senha é guardada em texto limpo.
2. **Lógica de Fidelização:** Sistema de categorias (**Bronze, Silver, Gold**) que controla o acesso aos veículos.

---

### 🛠️ Tecnologias Utilizadas
* **Python / Flask** (Core e Web)
* **SQLAlchemy** (Base de Dados SQL)
* **Flask-Login** (Autenticação)
* **Werkzeug** (Criptografia/Hash)

---

### 🚀 Como Instalar e Rodar
1. **Clona o repositório:** `git clone https://github.com/BBevilaqua12/RentCar-Flask.git`
2. **Cria o ambiente virtual:** `python -m venv venv`
3. **Instala as dependências:** `pip install -r requirements.txt`
4. **Inicia a aplicação:** `python app.py`

---

### 🤝 Contribuições
Se este projeto te ajudou, deixa uma ⭐! Feedbacks são sempre bem-vindos.