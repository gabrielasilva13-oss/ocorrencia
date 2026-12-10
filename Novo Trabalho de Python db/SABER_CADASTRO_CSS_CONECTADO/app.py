import mysql.connector
from flask import (
    Flask, redirect, render_template, request,
    url_for, flash, jsonify,
)
from conexao import conectar

app = Flask(__name__)
app.secret_key = "troque-esta-chave-em-producao"


# ---------- HELPERS ----------
def listar_turmas():
    con = conectar()
    cursor = con.cursor()
    cursor.execute("SELECT id, descricao FROM turma ORDER BY descricao")
    turmas = cursor.fetchall()
    cursor.close()
    con.close()
    return turmas


def listar_turmas_com_total():
    con = conectar()
    cursor = con.cursor()
    cursor.execute(
        """
        SELECT t.id,
               t.descricao,
               COUNT(a.matricula) AS total_alunos
        FROM turma t
        LEFT JOIN aluno a ON a.turma_id = t.id
        GROUP BY t.id, t.descricao
        ORDER BY t.descricao
        """
    )
    turmas = cursor.fetchall()
    cursor.close()
    con.close()
    return turmas


def listar_tipos():
    con = conectar()
    cursor = con.cursor()
    cursor.execute("SELECT id, descricao FROM tipo_ocorrencia ORDER BY descricao")
    tipos = cursor.fetchall()
    cursor.close()
    con.close()
    return tipos


def listar_alunos():
    con = conectar()
    cursor = con.cursor()
    cursor.execute(
        """
        SELECT a.matricula, a.nome, a.sobrenome, a.sexo, a.email,
               t.descricao AS turma
        FROM aluno a
        JOIN turma t ON t.id = a.turma_id
        ORDER BY a.nome
        """
    )
    alunos = cursor.fetchall()
    cursor.close()
    con.close()
    return alunos


# Correção: A tabela professor tem a coluna 'descricao', não 'nome'
def listar_professores():
    con = conectar()
    cursor = con.cursor()
    cursor.execute("SELECT id, descricao FROM professor ORDER BY descricao")
    professores = cursor.fetchall()
    cursor.close()
    con.close()
    return professores


# Correção: Removido o 'email' e trocado 'nome' por 'descricao'
def listar_professores_com_total():
    con = conectar()
    cursor = con.cursor()
    cursor.execute("""
        SELECT p.id, p.descricao, COUNT(m.id) AS total_materias
        FROM professor p
        LEFT JOIN materia m ON m.professor_id = p.id
        GROUP BY p.id, p.descricao
        ORDER BY p.descricao
    """)
    professores = cursor.fetchall()
    cursor.close()
    con.close()
    return professores


# Correção: Trocado p.nome por p.descricao
def listar_materias():
    con = conectar()
    cursor = con.cursor()
    cursor.execute("""
        SELECT m.id, m.nome, p.descricao AS professor
        FROM materia m
        LEFT JOIN professor p ON p.id = m.professor_id
        ORDER BY m.nome
    """)
    materias = cursor.fetchall()
    cursor.close()
    con.close()
    return materias


# ---------- HOME ----------
@app.route("/")
def home():
    return render_template("index.html")


# ---------- OCORRÊNCIAS (LISTAGEM) ----------
@app.route("/ocorrencias")
def ocorrencias():
    con = conectar()
    cursor = con.cursor()
    cursor.execute(
        """
        SELECT o.id,
               a.matricula,
               CONCAT(a.nome, ' ', a.sobrenome) AS aluno,
               t.descricao AS turma,
               tp.descricao AS tipo,
               m.nome AS materia,
               o.gravidade,
               o.descricao,
               o.data_ocorrencia,
               o.status
        FROM ocorrencia o
        JOIN aluno a            ON a.matricula = o.matricula
        JOIN turma t            ON t.id = a.turma_id
        JOIN tipo_ocorrencia tp ON tp.id = o.tipo_id
        LEFT JOIN materia m     ON m.id = o.materia_id
        ORDER BY o.data_ocorrencia DESC, o.id DESC
        """
    )
    lista = cursor.fetchall()
    cursor.close()
    con.close()
    return render_template("ocorrencias.html", ocorrencias=lista)


# ---------- CADASTRAR OCORRÊNCIA ----------
@app.route("/ocorrencias/nova", methods=["GET", "POST"])
def cadastrar_ocorrencia():
    turmas = listar_turmas()
    tipos = listar_tipos()
    materias = listar_materias()

    if request.method == "POST":
        matricula       = request.form["matricula"]
        tipo_id         = request.form["tipo_id"]
        materia_id      = request.form.get("materia_id")
        gravidade       = request.form["gravidade"]
        descricao       = request.form["descricao"]
        data_ocorrencia = request.form["data_ocorrencia"]
        status          = request.form.get("status", "Aberta")

        if materia_id == "":
            materia_id = None

        con = conectar()
        cursor = con.cursor()
        cursor.execute(
            """
            INSERT INTO ocorrencia
                (matricula, tipo_id, materia_id, gravidade, descricao, data_ocorrencia, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (matricula, tipo_id, materia_id, gravidade, descricao, data_ocorrencia, status),
        )
        con.commit()
        cursor.close()
        con.close()
        flash("Ocorrência cadastrada com sucesso!", "success")
        return redirect(url_for("ocorrencias"))

    return render_template(
        "cadastrar_ocorrencia.html", turmas=turmas, tipos=tipos, materias=materias
    )


# ---------- EDITAR OCORRÊNCIA ----------
@app.route("/ocorrencias/editar/<int:id>", methods=["GET", "POST"])
def editar_ocorrencia(id):
    turmas = listar_turmas()
    tipos  = listar_tipos()
    materias = listar_materias()

    if request.method == "POST":
        matricula       = request.form["matricula"]
        tipo_id         = request.form["tipo_id"]
        materia_id      = request.form.get("materia_id")
        gravidade       = request.form["gravidade"]
        descricao       = request.form["descricao"]
        data_ocorrencia = request.form["data_ocorrencia"]
        status          = request.form["status"]

        if materia_id == "":
            materia_id = None

        con = conectar()
        cursor = con.cursor()
        cursor.execute(
            """
            UPDATE ocorrencia
               SET matricula=%s, tipo_id=%s, materia_id=%s, gravidade=%s,
                   descricao=%s, data_ocorrencia=%s, status=%s
             WHERE id=%s
            """,
            (matricula, tipo_id, materia_id, gravidade, descricao,
             data_ocorrencia, status, id),
        )
        con.commit()
        cursor.close()
        con.close()
        flash("Ocorrência atualizada!", "success")
        return redirect(url_for("ocorrencias"))

    con = conectar()
    cursor = con.cursor()
    cursor.execute(
        """
        SELECT id, matricula, tipo_id, materia_id, gravidade, descricao, data_ocorrencia, status
        FROM ocorrencia WHERE id=%s
        """,
        (id,),
    )
    ocorrencia = cursor.fetchone()
    cursor.close()
    con.close()

    if not ocorrencia:
        flash("Ocorrência não encontrada.", "error")
        return redirect(url_for("ocorrencias"))

    return render_template(
        "editar_ocorrencia.html",
        ocorrencia=ocorrencia, turmas=turmas, tipos=tipos, materias=materias
    )


# ---------- EXCLUIR OCORRÊNCIA ----------
@app.route("/ocorrencias/excluir/<int:id>")
def excluir_ocorrencia(id):
    con = conectar()
    cursor = con.cursor()
    cursor.execute("DELETE FROM ocorrencia WHERE id=%s", (id,))
    con.commit()
    cursor.close()
    con.close()
    flash("Ocorrência removida.", "success")
    return redirect(url_for("ocorrencias"))


# ---------- ALUNOS ----------
@app.route("/alunos")
def alunos():
    return render_template("alunos.html", alunos=listar_alunos())


@app.route("/alunos/novo", methods=["GET", "POST"])
def cadastrar_aluno():
    turmas = listar_turmas()
    if request.method == "POST":
        matricula = request.form["matricula"]
        nome      = request.form["nome"]
        sobrenome = request.form["sobrenome"]
        sexo      = request.form["sexo"]
        email     = request.form["email"]
        senha     = request.form["senha"]
        turma_id  = request.form["turma_id"]

        con = conectar()
        cursor = con.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO aluno
                    (matricula, nome, sobrenome, sexo, email, senha_hash, turma_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (matricula, nome, sobrenome, sexo, email, senha, turma_id),
            )
            con.commit()
            flash("Aluno cadastrado!", "success")
        except mysql.connector.IntegrityError:
            flash("Matrícula ou e-mail já cadastrado.", "error")
        finally:
            cursor.close()
            con.close()

        return redirect(url_for("alunos"))

    return render_template("cadastrar_aluno.html", turmas=turmas)


# ---------- TURMAS ----------
@app.route("/turmas")
def turmas():
    return render_template("turmas.html", turmas=listar_turmas_com_total())


@app.route("/turmas/nova", methods=["GET", "POST"])
def cadastrar_turma():
    if request.method == "POST":
        descricao = request.form["descricao"].strip()

        if not descricao:
            flash("Informe a descrição da turma.", "error")
            return redirect(url_for("cadastrar_turma"))

        con = conectar()
        cursor = con.cursor()
        try:
            cursor.execute(
                "INSERT INTO turma (descricao) VALUES (%s)",
                (descricao,),
            )
            con.commit()
            flash("Turma cadastrada!", "success")
        except mysql.connector.IntegrityError:
            flash("Já existe uma turma com essa descrição.", "error")
        finally:
            cursor.close()
            con.close()

        return redirect(url_for("turmas"))

    return render_template("cadastrar_turma.html")


@app.route("/turmas/excluir/<int:id>")
def excluir_turma(id):
    con = conectar()
    cursor = con.cursor()
    try:
        cursor.execute("DELETE FROM turma WHERE id=%s", (id,))
        con.commit()
        flash("Turma removida.", "success")
    except mysql.connector.IntegrityError:
        flash(
            "Não é possível excluir: há alunos vinculados a esta turma.",
            "error",
        )
    finally:
        cursor.close()
        con.close()

    return redirect(url_for("turmas"))


# ---------- MATÉRIAS ----------
@app.route("/materias")
def materias():
    return render_template("materias.html", materias=listar_materias())


@app.route("/materias/nova", methods=["GET", "POST"])
def cadastrar_materia():
    professores = listar_professores()
    
    if request.method == "POST":
        nome = request.form["nome"].strip()
        professor_id = request.form.get("professor_id")
        
        if professor_id == "":
            professor_id = None

        if not nome:
            flash("Informe o nome da matéria.", "error")
            return redirect(url_for("cadastrar_materia"))

        con = conectar()
        cursor = con.cursor()
        try:
            cursor.execute(
                "INSERT INTO materia (nome, professor_id) VALUES (%s, %s)",
                (nome, professor_id),
            )
            con.commit()
            flash("Matéria cadastrada!", "success")
        except mysql.connector.IntegrityError:
            flash("Essa matéria já existe.", "error")
        finally:
            cursor.close()
            con.close()

        return redirect(url_for("materias"))

    return render_template("cadastrar_materia.html", professores=professores)


@app.route("/materias/excluir/<int:id>")
def excluir_materia(id):
    con = conectar()
    cursor = con.cursor()
    try:
        cursor.execute("DELETE FROM materia WHERE id=%s", (id,))
        con.commit()
        flash("Matéria removida.", "success")
    except mysql.connector.IntegrityError:
        flash("Não é possível excluir: há ocorrências vinculadas a esta matéria.", "error")
    finally:
        cursor.close()
        con.close()

    return redirect(url_for("materias"))


# ---------- PROFESSORES ----------
@app.route("/professores")
def professores():
    return render_template("professores.html", professores=listar_professores_com_total())


@app.route("/professores/novo", methods=["GET", "POST"])
def cadastrar_professor():
    if request.method == "POST":
        # Correção: O formulário envia 'descricao' agora
        descricao = request.form["descricao"].strip()

        if not descricao:
            flash("Informe o nome do professor.", "error")
            return redirect(url_for("cadastrar_professor"))

        con = conectar()
        cursor = con.cursor()
        try:
            # Correção: Insere apenas a descricao
            cursor.execute(
                "INSERT INTO professor (descricao) VALUES (%s)",
                (descricao,),
            )
            con.commit()
            flash("Professor cadastrado!", "success")
        except mysql.connector.IntegrityError:
            flash("Erro ao cadastrar. Verifique se o nome já existe.", "error")
        finally:
            cursor.close()
            con.close()

        return redirect(url_for("professores"))

    return render_template("cadastrar_professor.html")


@app.route("/professores/excluir/<int:id>")
def excluir_professor(id):
    con = conectar()
    cursor = con.cursor()
    try:
        cursor.execute("DELETE FROM professor WHERE id=%s", (id,))
        con.commit()
        flash("Professor removido.", "success")
    except mysql.connector.IntegrityError:
        flash("Não é possível excluir: este professor está vinculado a uma ou mais matérias.", "error")
    finally:
        cursor.close()
        con.close()

    return redirect(url_for("professores"))


# ---------- API AUXILIAR (AJAX dos selects) ----------
@app.route("/api/alunos")
def api_alunos():
    turma_id = request.args.get("turma")
    con = conectar()
    cursor = con.cursor(dictionary=True)
    if turma_id:
        cursor.execute(
            "SELECT matricula, nome, sobrenome FROM aluno "
            "WHERE turma_id=%s ORDER BY nome",
            (turma_id,),
        )
    else:
        cursor.execute(
            "SELECT matricula, nome, sobrenome FROM aluno ORDER BY nome"
        )
    dados = cursor.fetchall()
    cursor.close()
    con.close()
    return jsonify(dados)


if __name__ == "__main__":
    app.run(debug=True)