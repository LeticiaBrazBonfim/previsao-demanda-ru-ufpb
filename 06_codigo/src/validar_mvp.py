
import json
from pathlib import Path
import pandas as pd
import math

RAIZ = Path(__file__).resolve().parents[1]

# Carregar a base real local
df = pd.read_csv(
    RAIZ / ".dados_locais/processado/base_acessos_ru_real.csv"
)

df["data"] = pd.to_datetime(df["data"])

# Carregar o JSON gerado a partir dos dados reais
with open(
    RAIZ / ".dados_locais/processado/mvp_local/medias-real.json",
    encoding="utf-8"
) as arquivo:
    base = json.load(arquivo)

data_previsao = pd.Timestamp(base["data_previsao"])

# Utilizar somente dados anteriores à previsão
historico = df[df["data"] < data_previsao].copy()

# Calcular o total de acessos por dia
totais_diarios = (
    historico.groupby("data")[
        "quantidade_acessos_registrados"
    ]
    .sum()
    .reset_index()
)

totais_diarios["dia_semana"] = (
    totais_diarios["data"].dt.weekday
)

dia_previsao = data_previsao.weekday()

# Calcular a média histórica independentemente
registros = totais_diarios[
    totais_diarios["dia_semana"] == dia_previsao
]

if not registros.empty:
    media_python = registros[
        "quantidade_acessos_registrados"
    ].mean()

    tabela = base["medias_semanais"]

    resultado_json = next(
        item for item in tabela
        if item["id_curso"] == "__todos__"
        and item["id_tipo_refeicao"] == "__todos__"
        and item["dia_semana"] == dia_previsao
    )

else:
    media_python = totais_diarios[
        "quantidade_acessos_registrados"
    ].mean()

    resultado_json = next(
        item for item in base["medias_gerais"]
        if item["id_curso"] == "__todos__"
        and item["id_tipo_refeicao"] == "__todos__"
    )

# Comparar com o resultado utilizado pelo MVP
media_json = resultado_json["media"]

print("=" * 45)
print("VALIDAÇÃO DO RU ANALYTICS")
print("=" * 45)

if math.isclose(
    media_python,
    media_json,
    abs_tol=0.00500001,
    rel_tol=0
):
    print("STATUS: APROVADO")
    print("A previsão corresponde à média histórica.")
else:
    print("STATUS: REPROVADO")
    print("Existe uma divergência nos cálculos.")

print("=" * 45)


# Validação de todas as médias disponíveis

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

historico["id_curso"] = (
    historico["id_curso"].astype(str)
)

historico["id_tipo_refeicao"] = (
    historico["id_tipo_refeicao"]
    .astype(str)
    .map(mapa_refeicoes)
)

if historico["id_tipo_refeicao"].isna().any():
    raise ValueError("Código de refeição desconhecido.")

TODOS = "__todos__"

aprovados = 0
reprovados = 0

for tabela in ["medias_semanais", "medias_gerais"]:

    for item in base[tabela]:

        grupo = historico.copy()

        curso = str(item["id_curso"])
        refeicao = str(item["id_tipo_refeicao"])

        if curso != TODOS:
            grupo = grupo[
                grupo["id_curso"] == curso
            ]

        if refeicao != TODOS:
            grupo = grupo[
                grupo["id_tipo_refeicao"] == refeicao
            ]

        if tabela == "medias_semanais":
            grupo = grupo[
                grupo["data"].dt.dayofweek
                == item["dia_semana"]
            ]

        totais = grupo.groupby("data")[
            "quantidade_acessos_registrados"
        ].sum()

        media_calculada = totais.mean()

        if math.isclose(
            media_calculada,
            item["media"],
            abs_tol=0.00500001,
            rel_tol=0
        ):
            aprovados += 1
        else:
            reprovados += 1

print("\nVALIDAÇÃO COMPLETA DAS MÉDIAS")
print("=" * 45)

print("Testes realizados:", aprovados + reprovados)
print("Testes aprovados:", aprovados)
print("Testes reprovados:", reprovados)

if reprovados == 0 and aprovados > 0:
    print("STATUS FINAL: APROVADO")
else:
    print("STATUS FINAL: REPROVADO")

print("=" * 45)