
import json
import math
from pathlib import Path
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]

df = pd.read_csv(
    RAIZ / "dados/bruto/mock/catraca_ru.csv",
    dtype={"id_curso": str}
)

with open(
    RAIZ / "mvp/medias-demo.json",
    encoding="utf-8"
) as arquivo:
    base = json.load(arquivo)

assert base["tipo_dados"] == "sintetico"

df["data"] = pd.to_datetime(
    df["data_hora_refeicao"]
).dt.normalize()

df = df[
    (df["nivel_ensino"] == "tecnico")
    & (df["data"] < pd.Timestamp(base["data_previsao"]))
].copy()

df["id_tipo_refeicao"] = df["tipo_refeicao"].map({
    "cafe_da_manha": "1",
    "almoco": "2",
    "jantar": "3"
})

df["dia_semana"] = df["data"].dt.dayofweek

TODOS = "__todos__"

aprovados = 0
reprovados = 0

for tabela in ["medias_semanais", "medias_gerais"]:

    for item in base[tabela]:

        grupo = df

        if item["id_curso"] != TODOS:
            grupo = grupo[
                grupo["id_curso"] == item["id_curso"]
            ]

        if item["id_tipo_refeicao"] != TODOS:
            grupo = grupo[
                grupo["id_tipo_refeicao"]
                == item["id_tipo_refeicao"]
            ]

        if tabela == "medias_semanais":
            grupo = grupo[
                grupo["dia_semana"] == item["dia_semana"]
            ]

        media_calculada = grupo.groupby("data").size().mean()

        if math.isclose(
            media_calculada,
            item["media"],
            abs_tol=0.00500001,
            rel_tol=0
        ):
            aprovados += 1
        else:
            reprovados += 1

print("=" * 45)
print("VALIDACAO DA BASE SINTETICA")
print("=" * 45)
print("Testes realizados:", aprovados + reprovados)
print("Testes aprovados:", aprovados)
print("Testes reprovados:", reprovados)

if reprovados == 0 and aprovados > 0:
    print("STATUS FINAL: APROVADO")
else:
    print("STATUS FINAL: REPROVADO")

print("=" * 45)