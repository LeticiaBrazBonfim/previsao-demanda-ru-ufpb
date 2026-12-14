import json
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]

BASE = RAIZ / ".dados_locais/processado/base_acessos_ru_real.csv"

SAIDA = RAIZ / ".dados_locais/processado/mvp_local/medias-real.json"

# Carregar a base real
df = pd.read_csv(
    BASE,
    dtype={
        "id_curso": str,
        "id_tipo_refeicao": str
    }
)

df["data"] = pd.to_datetime(df["data"])


# Padronização dos códigos de refeição equivalentes
mapa_refeicoes = {
    "1": "1",
    "4": "1",
    "2": "2",
    "5": "2",
    "3": "3",
    "6": "3",
    "7": "7",
    "8": "7"
}

nomes_refeicoes = {
    "1": "Café da manhã",
    "2": "Almoço",
    "3": "Jantar",
    "7": "Lanche noturno"
}

total_antes = df["quantidade_acessos_registrados"].sum()

# Unificar os identificadores
df["id_tipo_refeicao"] = (
    df["id_tipo_refeicao"].map(mapa_refeicoes)
)

if df["id_tipo_refeicao"].isna().any():
    raise ValueError("Código de refeição não identificado.")

# Padronizar os nomes
df["tipo_refeicao"] = (
    df["id_tipo_refeicao"].map(nomes_refeicoes)
)

# Somar os acessos das refeições equivalentes
df = (
    df.groupby(
        [
            "data",
            "id_curso",
            "curso_nome",
            "id_tipo_refeicao",
            "tipo_refeicao"
        ],
        as_index=False,
        dropna=False
    )["quantidade_acessos_registrados"]
    .sum()
)

total_depois = df["quantidade_acessos_registrados"].sum()

# Garantir que nenhum acesso foi perdido
assert total_antes == total_depois, "Erro na agregação."

print("Refeições padronizadas com sucesso!")
print("Integridade dos acessos confirmada!")


# Definir a data da previsão
data_previsao = pd.Timestamp(
    input("Data da previsao (AAAA-MM-DD): ")
).normalize()

# Utilizar somente informações anteriores à previsão
historico = df[df["data"] < data_previsao].copy()

if historico.empty:
    raise ValueError("Historico insuficiente.")


# Criar os agrupamentos da opção Todos
TODOS = "__todos__"

if (
    historico["id_curso"].eq(TODOS).any()
    or historico["id_tipo_refeicao"].eq(TODOS).any()
):
    raise ValueError("Identificador reservado já existente.")

coluna_acessos = "quantidade_acessos_registrados"

# Consolidar os acessos diários originais
original = historico.copy()

# Todos os cursos por refeição
todos_cursos = (
    original.groupby(
        ["data", "id_tipo_refeicao", "tipo_refeicao"],
        as_index=False
    )[coluna_acessos]
    .sum()
)

todos_cursos["id_curso"] = TODOS
todos_cursos["curso_nome"] = "Todos os cursos"

# Todas as refeições por curso
todas_refeicoes = (
    original.groupby(
        ["data", "id_curso", "curso_nome"],
        as_index=False,
        dropna=False
    )[coluna_acessos]
    .sum()
)

todas_refeicoes["id_tipo_refeicao"] = TODOS
todas_refeicoes["tipo_refeicao"] = "Todas as refeições"

# Total diário de acessos
total_diario = (
    original.groupby(
        ["data"],
        as_index=False
    )[coluna_acessos]
    .sum()
)

total_diario["id_curso"] = TODOS
total_diario["curso_nome"] = "Todos os cursos"

total_diario["id_tipo_refeicao"] = TODOS
total_diario["tipo_refeicao"] = "Todas as refeições"

# Reunir os quatro níveis de análise
historico = pd.concat(
    [
        original,
        todos_cursos,
        todas_refeicoes,
        total_diario
    ],
    ignore_index=True
)

# Identificar o dia da semana
historico["dia_semana"] = historico["data"].dt.dayofweek

print("Agrupamentos do MVP criados com sucesso!")


# Identificadores utilizados no agrupamento
chaves = ["id_curso", "id_tipo_refeicao"]

# Média histórica por dia da semana
medias_semanais = (
    historico.groupby(chaves + ["dia_semana"])
    ["quantidade_acessos_registrados"]
    .mean()
    .round(2)
    .reset_index(name="media")
)

# Média geral por curso e refeição
medias_gerais = (
    historico.groupby(chaves)
    ["quantidade_acessos_registrados"]
    .mean()
    .round(2)
    .reset_index(name="media")
)

# Catálogo de cursos
cursos = (
    historico[["id_curso", "curso_nome"]]
    .dropna()
    .drop_duplicates()
    .sort_values("curso_nome")
)

# Catálogo de refeições
refeicoes = (
    historico[["id_tipo_refeicao", "tipo_refeicao"]]
    .dropna()
    .drop_duplicates()
    .sort_values("tipo_refeicao")
)

# Estrutura do JSON
resultado = {
    "tipo_dados": "real_local",
    "data_previsao": data_previsao.strftime("%Y-%m-%d"),
    "data_corte": (
        data_previsao - pd.Timedelta(days=1)
    ).strftime("%Y-%m-%d"),
    "modelo": "Media historica por dia da semana",
    "cursos": cursos.to_dict("records"),
    "refeicoes": refeicoes.to_dict("records"),
    "medias_semanais": medias_semanais.to_dict("records"),
    "medias_gerais": medias_gerais.to_dict("records")
}

# Exportar o JSON exclusivamente para a pasta local
SAIDA.parent.mkdir(parents=True, exist_ok=True)

with open(SAIDA, "w", encoding="utf-8") as arquivo:
    json.dump(
        resultado,
        arquivo,
        ensure_ascii=False,
        indent=4,
        allow_nan=False
    )

print("JSON gerado com sucesso!")
print("Arquivo:", SAIDA.relative_to(RAIZ))
