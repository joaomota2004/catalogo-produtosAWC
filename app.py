from flask import Flask, render_template, request, redirect
import sqlite3
import os
import openpyxl
import requests

app = Flask(__name__)

# -----------------------------------
# PASTA UPLOAD
# -----------------------------------

UPLOAD_FOLDER = "static/uploads"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# -----------------------------------
# CRIAR BANCO
# -----------------------------------

def criar_banco():

    conexao = sqlite3.connect("database.db")

    cursor = conexao.cursor()

    # TABELA PRODUTOS
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS produtos (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        nome TEXT NOT NULL,

        codigo TEXT NOT NULL,

        categoria TEXT NOT NULL,

        imagem TEXT,

        tipo_imagem TEXT
    )
    """)

    # TABELA CATEGORIAS
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS categorias (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        nome TEXT NOT NULL UNIQUE
    )
    """)

    conexao.commit()
    conexao.close()

criar_banco()

# -----------------------------------
# CLIENTE
# -----------------------------------

@app.route("/")
def cliente():

    conexao = sqlite3.connect("database.db")

    cursor = conexao.cursor()

    # PRODUTOS
    cursor.execute("""
    SELECT * FROM produtos
    ORDER BY id DESC
    """)

    produtos = cursor.fetchall()

    # CATEGORIAS
    cursor.execute("""
    SELECT * FROM categorias
    ORDER BY nome
    """)

    categorias = cursor.fetchall()

    conexao.close()

    return render_template(
        "cliente.html",
        produtos=produtos,
        categorias=categorias
    )

# -----------------------------------
# BUSCA
# -----------------------------------

@app.route("/buscar")
def buscar():

    pesquisa = request.args.get("pesquisa")

    conexao = sqlite3.connect("database.db")

    cursor = conexao.cursor()

    cursor.execute("""
    SELECT * FROM produtos

    WHERE nome LIKE ?

    ORDER BY id DESC
    """, ('%' + pesquisa + '%',))

    produtos = cursor.fetchall()

    cursor.execute("""
    SELECT * FROM categorias
    ORDER BY nome
    """)

    categorias = cursor.fetchall()

    conexao.close()

    return render_template(
        "cliente.html",
        produtos=produtos,
        categorias=categorias
    )

# -----------------------------------
# FILTRAR CATEGORIA
# -----------------------------------

@app.route("/categoria/<categoria>")
def categoria(categoria):

    conexao = sqlite3.connect("database.db")

    cursor = conexao.cursor()

    cursor.execute("""
    SELECT * FROM produtos

    WHERE categoria = ?

    ORDER BY id DESC
    """, (categoria,))

    produtos = cursor.fetchall()

    cursor.execute("""
    SELECT * FROM categorias
    ORDER BY nome
    """)

    categorias = cursor.fetchall()

    conexao.close()

    return render_template(
        "cliente.html",
        produtos=produtos,
        categorias=categorias
    )

# -----------------------------------
# ADMIN
# -----------------------------------

@app.route("/admin")
def admin():

    return render_template("admin.html")

# -----------------------------------
# PRODUTOS ADMIN
# -----------------------------------

@app.route("/admin/produtos")
def produtos_admin():

    conexao = sqlite3.connect("database.db")

    cursor = conexao.cursor()

    cursor.execute("""
    SELECT * FROM produtos
    ORDER BY id DESC
    """)

    produtos = cursor.fetchall()

    conexao.close()

    return render_template(
        "produtos.html",
        produtos=produtos
    )

# -----------------------------------
# NOVO PRODUTO
# -----------------------------------

@app.route("/admin/novo")
def novo_produto():

    conexao = sqlite3.connect("database.db")

    cursor = conexao.cursor()

    cursor.execute("""
    SELECT * FROM categorias
    ORDER BY nome
    """)

    categorias = cursor.fetchall()

    conexao.close()

    return render_template(
        "novo_produto.html",
        categorias=categorias
    )

# -----------------------------------
# SALVAR PRODUTO
# -----------------------------------

@app.route("/salvar", methods=["POST"])
def salvar():

    nome = request.form["nome"]

    codigo = request.form["codigo"]

    categoria = request.form["categoria"]

    imagem = request.files["imagem"]

    nome_imagem = imagem.filename

    caminho = os.path.join(
        UPLOAD_FOLDER,
        nome_imagem
    )

    imagem.save(caminho)

    conexao = sqlite3.connect("database.db")

    cursor = conexao.cursor()

    cursor.execute("""
    INSERT INTO produtos
    (nome, codigo, categoria, imagem, tipo_imagem)

    VALUES (?, ?, ?, ?, ?)
    """, (
        nome,
        codigo,
        categoria,
        nome_imagem,
        "upload"
    ))

    conexao.commit()
    conexao.close()

    return redirect("/admin/produtos")

# -----------------------------------
# EDITAR PRODUTO
# -----------------------------------

@app.route("/editar/<int:id>")
def editar(id):

    conexao = sqlite3.connect("database.db")

    cursor = conexao.cursor()

    cursor.execute("""
    SELECT * FROM produtos
    WHERE id = ?
    """, (id,))

    produto = cursor.fetchone()

    cursor.execute("""
    SELECT * FROM categorias
    ORDER BY nome
    """)

    categorias = cursor.fetchall()

    conexao.close()

    return render_template(
        "editar.html",
        produto=produto,
        categorias=categorias
    )

# -----------------------------------
# ATUALIZAR PRODUTO
# -----------------------------------

@app.route("/atualizar/<int:id>", methods=["POST"])
def atualizar(id):

    nome = request.form["nome"]

    codigo = request.form["codigo"]

    categoria = request.form["categoria"]

    conexao = sqlite3.connect("database.db")

    cursor = conexao.cursor()

    imagem = request.files["imagem"]

    # NOVA IMAGEM
    if imagem.filename != "":

        nome_imagem = imagem.filename

        caminho = os.path.join(
            UPLOAD_FOLDER,
            nome_imagem
        )

        imagem.save(caminho)

        cursor.execute("""
        UPDATE produtos

        SET nome = ?,
            codigo = ?,
            categoria = ?,
            imagem = ?,
            tipo_imagem = ?

        WHERE id = ?
        """, (
            nome,
            codigo,
            categoria,
            nome_imagem,
            "upload",
            id
        ))

    # SEM NOVA IMAGEM
    else:

        cursor.execute("""
        UPDATE produtos

        SET nome = ?,
            codigo = ?,
            categoria = ?

        WHERE id = ?
        """, (
            nome,
            codigo,
            categoria,
            id
        ))

    conexao.commit()
    conexao.close()

    return redirect("/admin/produtos")

# -----------------------------------
# EXCLUIR PRODUTO
# -----------------------------------

@app.route("/excluir/<int:id>")
def excluir(id):

    conexao = sqlite3.connect("database.db")

    cursor = conexao.cursor()

    cursor.execute("""
    SELECT imagem FROM produtos
    WHERE id = ?
    """, (id,))

    produto = cursor.fetchone()

    if produto:

        imagem = produto[0]

        caminho_imagem = os.path.join(
            UPLOAD_FOLDER,
            imagem
        )

        if os.path.exists(caminho_imagem):

            try:
                os.remove(caminho_imagem)
            except:
                pass

    cursor.execute("""
    DELETE FROM produtos
    WHERE id = ?
    """, (id,))

    conexao.commit()
    conexao.close()

    return redirect("/admin/produtos")

# -----------------------------------
# CATEGORIAS ADMIN
# -----------------------------------

@app.route("/admin/categorias")
def categorias_admin():

    conexao = sqlite3.connect("database.db")

    cursor = conexao.cursor()

    cursor.execute("""
    SELECT * FROM categorias
    ORDER BY nome
    """)

    categorias = cursor.fetchall()

    conexao.close()

    return render_template(
        "categorias.html",
        categorias=categorias
    )

# -----------------------------------
# NOVA CATEGORIA
# -----------------------------------

@app.route("/nova_categoria", methods=["POST"])
def nova_categoria():

    nome = request.form["nome"]

    conexao = sqlite3.connect("database.db")

    cursor = conexao.cursor()

    try:

        cursor.execute("""
        INSERT INTO categorias (nome)
        VALUES (?)
        """, (nome,))

        conexao.commit()

    except:
        pass

    conexao.close()

    return redirect("/admin/categorias")

# -----------------------------------
# EXCLUIR CATEGORIA
# -----------------------------------

@app.route("/excluir_categoria/<int:id>")
def excluir_categoria(id):

    conexao = sqlite3.connect("database.db")

    cursor = conexao.cursor()

    cursor.execute("""
    DELETE FROM categorias
    WHERE id = ?
    """, (id,))

    conexao.commit()
    conexao.close()

    return redirect("/admin/categorias")

# -----------------------------------
# IMPORTAR EXCEL
# -----------------------------------

@app.route("/admin/importar")
def importar():

    return render_template("importar.html")

# -----------------------------------
# PROCESSAR IMPORTAÇÃO
# -----------------------------------

@app.route("/processar_importacao", methods=["POST"])
def processar_importacao():

    arquivo = request.files["arquivo"]

    caminho_excel = os.path.join(
        UPLOAD_FOLDER,
        arquivo.filename
    )

    arquivo.save(caminho_excel)

    planilha = openpyxl.load_workbook(caminho_excel)

    pagina = planilha.active

    conexao = sqlite3.connect("database.db")

    cursor = conexao.cursor()

    for linha in pagina.iter_rows(min_row=2):

        try:

            # -----------------------------------
            # COLUNAS DA PLANILHA
            # ID | PRODUTO | CATEGORIA | Produto vendido em | Unidades x caixa | URL FOTO
            # -----------------------------------

            codigo = str(linha[0].value).strip()

            nome = str(linha[1].value).strip()

            categoria_valor = linha[2].value
            categoria = str(categoria_valor).strip() if categoria_valor else "Sem Categoria"

            imagem_url_valor = linha[5].value  # URL FOTO está na coluna 6 (índice 5)
            imagem_url = str(imagem_url_valor).strip() if imagem_url_valor else ""

            # IGNORA LINHAS VAZIAS
            if nome == "None" or not nome:
                continue

            # -----------------------------------
            # CRIAR CATEGORIA AUTOMATICAMENTE
            # -----------------------------------

            if not categoria or categoria == "None":
                categoria = "Sem Categoria"

            try:
                cursor.execute("""
                INSERT OR IGNORE INTO categorias (nome)
                VALUES (?)
                """, (categoria,))
            except:
                pass

            # -----------------------------------
            # CONVERTER GOOGLE DRIVE
            # -----------------------------------

            if imagem_url and "drive.google.com" in imagem_url:

                if "id=" in imagem_url:

                    file_id = imagem_url.split("id=")[1].split("&")[0]

                elif "/d/" in imagem_url:

                    file_id = imagem_url.split("/d/")[1].split("/")[0]

                else:

                    file_id = None

                if file_id:

                    imagem_url = (
                        f"https://drive.google.com/uc?export=download&id={file_id}"
                    )

            # -----------------------------------
            # BAIXAR IMAGEM
            # -----------------------------------

            nome_imagem = f"{codigo}.jpg"

            caminho_imagem = os.path.join(
                UPLOAD_FOLDER,
                nome_imagem
            )

            imagem_salva = ""

            if imagem_url:

                try:

                    response = requests.get(imagem_url, timeout=10)

                    if response.status_code == 200:

                        with open(caminho_imagem, "wb") as f:

                            f.write(response.content)

                        imagem_salva = nome_imagem

                except Exception as erro_img:

                    print("ERRO AO BAIXAR IMAGEM:", erro_img)

            # -----------------------------------
            # SALVAR NO BANCO
            # -----------------------------------

            cursor.execute("""
            INSERT INTO produtos
            (nome, codigo, categoria, imagem, tipo_imagem)

            VALUES (?, ?, ?, ?, ?)
            """, (
                nome,
                codigo,
                categoria,
                imagem_salva,
                "upload"
            ))

        except Exception as erro:

            print("ERRO:", erro)

            continue

    conexao.commit()
    conexao.close()

    return redirect("/admin/produtos")

# -----------------------------------

if __name__ == "__main__":
    app.run(debug=True)