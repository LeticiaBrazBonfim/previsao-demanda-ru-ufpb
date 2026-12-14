"""Gera a base local de registros observados na extração do RU."""

from pathlib import Path
from tempfile import NamedTemporaryFile

import pandas as pd


RAIZ = Path(__file__).resolve().parents[1]
BRUTOS = RAIZ / ".dados_locais/bruto/real"
SAIDA = RAIZ / ".dados_locais/processado/base_acessos_ru_real.csv"
CHAVE = ["data", "restaurante_campus", "id_tipo_refeicao", "id_curso"]
CAMPOS_ACESSO = [
    "codigo_discente",
    "restaurante_campus",
    "id_tipo_refeicao",
    "tipo_refeicao",
    "data_refeicao_30min",
    "nivel_ensino",
    "id_curso",
]


def ler_csv(nome: str, colunas: list[str]) -> pd.DataFrame:
    """Lê os identificadores como texto, inclusive quando são numéricos."""
    tabela = pd.read_csv(
        BRUTOS / nome, usecols=colunas, dtype="string", encoding="utf-8-sig"
    )
    for coluna in colunas:
        tabela[coluna] = tabela[coluna].str.strip().replace("", pd.NA)
    if tabela.empty or tabela[colunas].isna().any().any():
        raise ValueError(f"{nome}: arquivo sem linhas ou campos necessários vazios.")
    return tabela


def gerar() -> None:
    """Reconcilia a extração e grava uma linha por combinação observada."""
    acessos = ler_csv("AcessoRUAluTecnico.csv.gz", CAMPOS_ACESSO)
    if not acessos["nivel_ensino"].eq("T").all():
        raise ValueError("A extração contém níveis de ensino além do técnico.")

    acessos["data"] = pd.to_datetime(
        acessos["data_refeicao_30min"], format="mixed", errors="coerce"
    ).dt.normalize()
    if acessos["data"].isna().any():
        raise ValueError("Há datas inválidas na extração de acessos.")

    tipos = acessos[["id_tipo_refeicao", "tipo_refeicao"]].drop_duplicates()
    if tipos["id_tipo_refeicao"].duplicated().any():
        raise ValueError("Há códigos de refeição com mais de um rótulo na extração.")

    campos_curso = ["id_curso", "curso_nome"]
    cursos = ler_csv("CursoEstruturaCurricular.csv.gz", campos_curso).drop_duplicates()
    chaves_discente = ["codigo_discente", "id_curso"]
    discentes = ler_csv("Discentes.csv.gz", chaves_discente)
    vinculos = acessos[chaves_discente].merge(
        discentes.drop_duplicates(),
        how="left",
        on=chaves_discente,
        validate="many_to_one",
        indicator=True,
    )
    sem_vinculo = int(vinculos["_merge"].eq("left_only").sum())

    base = (
        acessos.groupby(CHAVE)
        .size()
        .rename("quantidade_acessos_registrados")
        .reset_index()
        .merge(tipos, on="id_tipo_refeicao", how="left", validate="many_to_one")
        .merge(cursos, on="id_curso", how="left", validate="many_to_one")
    )
    quantidade = base["quantidade_acessos_registrados"]
    if base.duplicated(CHAVE).any() or int(quantidade.sum()) != len(acessos):
        raise ValueError("A agregação não reconciliou com a extração de acessos.")

    # O CSV contém apenas combinações observadas. Nenhum zero é imputado.
    colunas = [*CHAVE, "tipo_refeicao", "curso_nome", "quantidade_acessos_registrados"]
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=SAIDA.parent, suffix=".tmp", delete=False) as arquivo:
        temporario = Path(arquivo.name)
    try:
        base[colunas].to_csv(temporario, index=False, date_format="%Y-%m-%d")
        temporario.replace(SAIDA)
    finally:
        temporario.unlink(missing_ok=True)

    print(f"Arquivo: {SAIDA.relative_to(RAIZ)}")
    print(f"Registros na extração: {len(acessos)} | Soma agregada: {quantidade.sum()}")
    print(
        f"Combinações observadas: {len(base)} | Dias observados: {base['data'].nunique()}"
    )
    print(
        f"Registros repetidos nas colunas da extração: {acessos.duplicated(CAMPOS_ACESSO).sum()}"
    )
    print(f"Registros sem vínculo no cadastro: {sem_vinculo}")
    print(
        f"Registros sem nome de curso no catálogo: {quantidade[base['curso_nome'].isna()].sum()}"
    )
    print(
        f"Registros por código de restaurante: {acessos['restaurante_campus'].value_counts().to_dict()}"
    )


if __name__ == "__main__":
    gerar()
