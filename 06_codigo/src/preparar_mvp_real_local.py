"""Prepara uma cópia local do painel com dados reais agregados. Não publicar."""
import argparse
import csv
import json
import shutil
import subprocess
from collections import Counter
from datetime import date
from decimal import Decimal
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BASE = RAIZ / ".dados_locais/processado/base_acessos_ru_real.csv"
DESTINO = RAIZ / ".dados_locais/processado/mvp_real_local"
ORIGEM = ".dados_locais/processado/base_acessos_ru_real.csv"
RESTAURANTE_ANALISADO = "3"
CUSTOS_SIMULADOS = {"1": 500, "2": 1200, "3": 1000, "4": 500, "5": 1200, "6": 1000}
COLUNA = "quantidade_acessos_registrados"

def ignorado(path):
    rel = path.relative_to(RAIZ).as_posix()
    if subprocess.run(["git","-C",str(RAIZ),"check-ignore","-q","--",rel]).returncode != 0:
        raise RuntimeError(f"Caminho não ignorado pelo Git: {rel}. Operação bloqueada.")

def trocar(texto, antigo, novo):
    if antigo not in texto:
        raise ValueError("Interface diferente da versão esperada. Não foi gerada a cópia real.")
    return texto.replace(antigo, novo)

def preparar(custo_lanche):
    arquivos = ["index.html","styles.css","app.js","historico-real.json",
                "assets/logo.svg","assets/ru-banner.webp"]
    for nome in arquivos:
        p = DESTINO / nome
        if not p.resolve().is_relative_to((RAIZ / ".dados_locais/processado").resolve()):
            raise RuntimeError("Destino fora da pasta local autorizada.")
        ignorado(p)
    ignorado(BASE)
    custos = {**CUSTOS_SIMULADOS, "7": custo_lanche, "8": custo_lanche}
    totais, nomes_cursos, nomes_refeicoes = Counter(), {}, {}
    soma, linhas = 0, 0
    with BASE.open(encoding="utf-8-sig",newline="") as f:
        reader = csv.DictReader(f)
        campos = {"data", "restaurante_campus", "id_curso", "curso_nome", "id_tipo_refeicao", "tipo_refeicao", COLUNA}
        if not campos.issubset(reader.fieldnames or []):
            raise ValueError(
                "Colunas necessárias ausentes. Regenere o CSV com gerar_base_acessos_ru_real.py."
            )
        for row in reader:
            if row["restaurante_campus"].strip() != RESTAURANTE_ANALISADO:
                continue
            d = date.fromisoformat(row["data"].strip()).isoformat()
            c = row["id_curso"].strip()
            nome = row["curso_nome"].strip()
            r = row["id_tipo_refeicao"].strip()
            nome_refeicao = row["tipo_refeicao"].strip()
            q = int(row[COLUNA])
            if r not in custos:
                raise ValueError(f"Código de refeição sem custo simulado definido: {r}.")
            if not c or c == "__todos__" or not nome_refeicao or not 0 <= q <= 2**53-1:
                raise ValueError("Registro inválido na base agregada.")
            if nome:
                if nomes_cursos.setdefault(c, nome) != nome:
                    raise ValueError("Mais de um nome encontrado para um código de curso.")
            if nomes_refeicoes.setdefault(r, nome_refeicao) != nome_refeicao:
                raise ValueError("Mais de um rótulo encontrado para um código de refeição.")
            totais[d,c,r] += q
            soma += q
            linhas += 1
    if not totais:
        raise ValueError(f"Não há acessos no recorte do restaurante {RESTAURANTE_ANALISADO}.")
    valor_total = sum(q * custos[r] for (_, _, r), q in totais.items())
    if sum(totais.values()) != soma or valor_total > 2**53 - 1:
        raise ValueError("Totais fora dos limites seguros ou divergentes da base filtrada.")
    registros = [[d,c,r,q] for (d,c,r),q in sorted(totais.items())]
    dados = {
        "tipo_dados":"real_local","origem":ORIGEM,"alvo":COLUNA,
        "restaurante_campus": RESTAURANTE_ANALISADO,
        "inicio":registros[0][0],"fim":registros[-1][0],
        "cursos":[{"id":c,"nome":nomes_cursos.get(c, "Curso "+c)} for c in sorted({x[1] for x in registros})],
        "refeicoes":[{"id":r,"nome":nome,"custo_centavos":custos[r]}
                     for r, nome in sorted(nomes_refeicoes.items())],
        "registros":registros
    }
    js = (RAIZ/"app/app.js").read_text(encoding="utf-8-sig")
    js = trocar(js,'b.tipo_dados!=="sintetico"', 'b.tipo_dados!=="real_local"')
    js = trocar(js,'b.origem!=="data/catraca_ru.csv"',f'b.origem!=="{ORIGEM}"')
    js = trocar(js,'!/^CURSO_TECNICO_[A-F]$/.test(c.nome)', '(typeof c.nome!=="string"||!c.nome.trim())')
    js = trocar(js,'fetch("historico-demo.json"', 'fetch("historico-real.json"')
    js = js.replace("Não é a base sintética autorizada.", "Não é a base real local autorizada.").replace("Curso fora do mock.", "Curso inválido.").replace("Base sintética disponível", "Base real de uso interno disponível").replace("histórico sintético. Gere historico-demo.json", "histórico real local. Gere historico-real.json")
    html = (RAIZ/"app/index.html").read_text(encoding="utf-8-sig")
    html = trocar(html,"Dados sintéticos","Dados reais · uso interno")
    html = html.replace("histórico sintético","histórico real local")
    aviso = f'<p class="aviso" role="note" style="border:2px solid #b45309;background:#fff7ed;color:#92400e;padding:12px;font-weight:700">DADOS REAIS — USO LOCAL RESTRITO. Recorte exploratório do restaurante {RESTAURANTE_ANALISADO}. Não publicar nem compartilhar este painel.</p>'
    if "</header>" not in html:
        raise ValueError("Cabeçalho não encontrado.")
    html = html.replace("</header>","</header>\n"+aviso,1)
    html = trocar(html,"Valores em R$ calculados com custo unitário simulado por refeição.",
                  "Valores em R$ calculados com custo unitário simulado por refeição. Não representam custos institucionais reais.")
    for nome in ["styles.css","assets/logo.svg","assets/ru-banner.webp"]:
        if not (RAIZ/"app"/nome).is_file():
            raise FileNotFoundError(f"Arquivo da interface ausente: {nome}")
    DESTINO.mkdir(parents=True,exist_ok=True)
    (DESTINO/"assets").mkdir(exist_ok=True)
    for nome in ["styles.css","assets/logo.svg","assets/ru-banner.webp"]:
        shutil.copyfile(RAIZ/"app"/nome,DESTINO/nome)
    (DESTINO/"app.js").write_text(js,encoding="utf-8")
    (DESTINO/"index.html").write_text(html,encoding="utf-8")
    (DESTINO/"historico-real.json").write_text(json.dumps(dados,ensure_ascii=False,separators=(",",":"),allow_nan=False),encoding="utf-8")
    print("BASE REAL LOCAL — ACESSO RESTRITO")
    print("Código do restaurante no recorte:", RESTAURANTE_ANALISADO)
    print("Linhas de entrada no recorte:", linhas)
    print("Combinações agregadas:",len(registros))
    print("Acessos reconciliados:",soma)
    print("Período:",dados["inicio"],"a",dados["fim"])
    print("Cursos:",len(dados["cursos"]),"| Refeições:",len(dados["refeicoes"]))
    print("STATUS: AGREGAÇÃO RECONCILIADA; confira a interface local.")
    print("Arquivo criado apenas em .dados_locais/processado/mvp_real_local.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--custo-lanche",default="5.00",help="Custo simulado em R$ para os códigos 7 e 8, padrão 5.00.")
    args = parser.parse_args()
    valor = Decimal(args.custo_lanche)
    if not valor.is_finite() or valor <= 0 or valor*100 != int(valor*100):
        parser.error("Informe um custo simulado positivo com até duas casas decimais.")
    preparar(int(valor*100))
