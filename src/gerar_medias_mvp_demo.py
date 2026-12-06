
import json
from pathlib import Path
import pandas as pd

# ==========================================
# CONFIGURAÇÕES
# ==========================================

RAIZ = Path(__file__).resolve().parents[1]

BASE = RAIZ / "dados/bruto/mock/catraca_ru.csv"
SAIDA = RAIZ / "mvp/medias-demo.json"

TODOS = "__todos__"

DATA_PREVISAO = pd.Timestamp("2026-12-07")
DATA_CORTE = DATA_PREVISAO - pd.Timedelta(days=1)

COLUNA = "quantidade_acessos_registrados"

# ==========================================
# CARREGAMENTO DOS DADOS SINTÉTICOS
# ==========================================

df = pd.read_csv(
    BASE,
    dtype={"id_curso": str}
)

df["data"] = pd.to_datetime(
    df["data_hora_refeicao"]
).dt.normalize()

df = df[
    (df["nivel_ensino"] == "tecnico")
    & (df["data"] < DATA_PREVISAO)
].copy()

if df.empty:
    raise ValueError("Histórico sintético insuficiente.")

if df["id_registro_utilizacao"].duplicated().any():
    raise ValueError("Existem registros duplicados.")

# ==========================================
# PADRONIZAÇÃO DAS REFEIÇÕES
# ==========================================

mapa_ids = {
    "cafe_da_manha": "1",
    "almoco": "2",
    "jantar": "3"
}

mapa_nomes = {
    "cafe_da_manha": "Café da manhã",
    "almoco": "Almoço",
    "jantar": "Jantar"
}

df["id_tipo_refeicao"] = (
    df["tipo_refeicao"].map(mapa_ids)
)

df["tipo_refeicao"] = (
    df["tipo_refeicao"].map(mapa_nomes)
)

df["curso_nome"] = df["curso"]

if df[
    ["id_curso", "curso_nome",
     "id_tipo_refeicao", "tipo_refeicao"]
].isna().any().any():
    raise ValueError("Existem identificadores inválidos.")

if TODOS in df["id_curso"].values:
    raise ValueError("Identificador reservado em uso.")

# ==========================================
# AGREGAÇÃO DIÁRIA DOS ACESSOS
# ==========================================

historico = (
    df.groupby([
        "data",
        "id_curso",
        "curso_nome",
        "id_tipo_refeicao",
        "tipo_refeicao"
    ])
    .size()
    .reset_index(name=COLUNA)
)

assert historico[COLUNA].sum() == len(df)

original = historico.copy()

# ==========================================
# TODOS OS CURSOS
# ==========================================

todos_cursos = (
    original.groupby([
        "data",
        "id_tipo_refeicao",
        "tipo_refeicao"
    ], as_index=False)[COLUNA].sum()
)

todos_cursos["id_curso"] = TODOS
todos_cursos["curso_nome"] = "Todos os cursos técnicos"

# ==========================================
# TODAS AS REFEIÇÕES
# ==========================================

todas_refeicoes = (
    original.groupby([
        "data",
        "id_curso",
        "curso_nome"
    ], as_index=False)[COLUNA].sum()
)

todas_refeicoes["id_tipo_refeicao"] = TODOS
todas_refeicoes["tipo_refeicao"] = "Todas as refeições"

# ==========================================
# TOTAL GERAL DIÁRIO
# ==========================================

total_diario = (
    original.groupby(
        "data", as_index=False
    )[COLUNA].sum()
)

total_diario["id_curso"] = TODOS
total_diario["curso_nome"] = "Todos os cursos técnicos"
total_diario["id_tipo_refeicao"] = TODOS
total_diario["tipo_refeicao"] = "Todas as refeições"


# ==========================================
# CONSOLIDAÇÃO
# ==========================================

bases: list[pd.DataFrame] = [
    pd.DataFrame(original),
    pd.DataFrame(todos_cursos),
    pd.DataFrame(todas_refeicoes),
    pd.DataFrame(total_diario)
]

historico = pd.concat(
    bases,
    ignore_index=True
)

historico["dia_semana"] = (
    historico["data"].dt.dayofweek
)

chaves = [
    "id_curso",
    "id_tipo_refeicao"
]

# ==========================================
# MÉDIAS HISTÓRICAS
# ==========================================

medias_semanais = (
    historico.groupby(
        chaves + ["dia_semana"]
    )[COLUNA]
    .mean()
    .round(2)
    .reset_index(name="media")
)

medias_gerais = (
    historico.groupby(chaves)[COLUNA]
    .mean()
    .round(2)
    .reset_index(name="media")
)

# ==========================================
# OPÇÕES DOS FILTROS
# ==========================================

cursos = (
    historico[["id_curso", "curso_nome"]]
    .drop_duplicates()
    .sort_values("curso_nome")
)

refeicoes = (
    historico[
        ["id_tipo_refeicao", "tipo_refeicao"]
    ]
    .drop_duplicates()
    .sort_values("tipo_refeicao")
)

# ==========================================
# ESTRUTURA DO JSON PÚBLICO
# ==========================================

resultado = {
    "tipo_dados": "sintetico",
    "data_previsao": DATA_PREVISAO.strftime("%Y-%m-%d"),
    "data_corte": DATA_CORTE.strftime("%Y-%m-%d"),
    "modelo": "Média histórica por dia da semana",
    "cursos": cursos.to_dict("records"),
    "refeicoes": refeicoes.to_dict("records"),
    "medias_semanais": medias_semanais.to_dict("records"),
    "medias_gerais": medias_gerais.to_dict("records")
}

# ==========================================
# EXPORTAÇÃO
# ==========================================

SAIDA.parent.mkdir(parents=True, exist_ok=True)

with open(SAIDA, "w", encoding="utf-8") as arquivo:
    json.dump(
        resultado,
        arquivo,
        ensure_ascii=False,
        indent=4,
        allow_nan=False
    )

print("=" * 45)
print("RU ANALYTICS - BASE PUBLICA")
print("=" * 45)
print("Tipo de dados: SINTETICOS")
print("Registros processados:", len(df))
print("Cursos técnicos:", len(cursos) - 1)
print("Refeições:", len(refeicoes) - 1)
print("Médias semanais:", len(medias_semanais))
print("Médias gerais:", len(medias_gerais))
print("Arquivo:", SAIDA.relative_to(RAIZ))
print("STATUS: JSON GERADO COM SUCESSO")
print("=" * 45)