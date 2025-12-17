from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask import render_template, request, redirect
import os

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///padaria.db"
db = SQLAlchemy()
db.init_app(app)

class Product(db.Model):
    __tablename__ = 'produto'
    id = db.Column(db.Integer, primary_key = True)
    nome = db.Column(db.String(20), nullable=False)
    ingredientes = db.Column(db.String(100))
    origem = db.Column(db.String(40))
    descricao = db.Column(db.String(500))
    imagem = db.Column(db.String(100))

    def __init__(self,
                            nome: str,
                            ingredientes: str,
                            origem: str,
                            descricao: str,
                            imagem: str) -> None:
                    self.nome = nome
                    self.ingredientes = ingredientes
                    self.origem = origem
                    self.descricao = descricao
                    self.imagem = imagem



@app.route("/")
def home():
    return render_template('base.html')
    
@app.route("/servicos")
def servicos():
    return render_template('servicos.html')

@app.route("/produtos", methods=["GET", "POST"])
def produtos():
    if request.method ==  "POST":
        termo = request.form["pesquisa"]
        resultado = db.session.execute(db.select(Product).filter(Product.nome.like(f'%{termo}%'))).scalars()
        return render_template("produtos.html", produtos=resultado)
    else:
        produtos =  db.session.execute(db.select(Product)).scalars()
        return render_template('produtos.html', produtos = produtos)

@app.route("/cadastrarprodutos", methods=["GET", "POST"])
def cadastrar_produtos():
    if request.method == "POST":
        dados = request.form
        imagem = request.files['imagem']
        produto = Product(dados['nome'],
                          dados['ingredientes'],
                          dados['origem'],
                          dados['descricao'],
                        imagem = imagem.filename)
        imagem.save(os.path.join('static/imagens', imagem.filename))
        print(produto.nome)
        db.session.add(produto)
        db.session.commit()

        status = {'type': 'sucesso', 'mensagem': f'o Produto {dados['nome']} foi Cadastrado com Sucesso.'}

        return render_template('CadastrarProduto.html', status= status)
    else:
        return render_template('CadastrarProduto.html')

@app.route("/editar_produto/<int:id>", methods=["GET", "POST"])
def editar_produto(id):
    produto = db.session.execute(
        db.select(Product).filter(Product.id == id)
    ).scalar()

    if request.method == "POST":
        dados = request.form
        imagem = request.files.get("imagem")

        produto.nome = dados.get("nome")
        produto.ingredientes = dados.get("ingredientes")
        produto.origem = dados.get("origem")
        produto.descricao = dados.get("descricao")

        if imagem and imagem.filename:
            produto.imagem = imagem.filename  # ou salve o arquivo também

        db.session.commit()
        return redirect("/produtos")

    # Se for GET → mostrar formulário
    return render_template("editarproduto.html", produto=produto)

@app.route("/deletar_produto/<int:id>")
def deletar_produto(id):
     produto_deletado = db.session.execute(db.select(Product).filter(Product.id == id)).scalar()
     db.session.delete(produto_deletado)
     db.session.commit()
     return redirect("/produtos")


@app.route("/sobre_projeto")
def sobreprojeto():
    return render_template("sobreoprojeto.html")

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        app.run()