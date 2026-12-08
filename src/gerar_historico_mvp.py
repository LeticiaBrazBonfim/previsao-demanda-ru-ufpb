"""Exporta exclusivamente acessos agregados do mock para o painel público."""
import csv
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BASE = RAIZ / "dados" / "bruto" / "mock" / "catraca_ru.csv"
SAIDA = RAIZ / "mvp" / "historico-demo.json"
REFEICOES = {
    "cafe_da_manha": {"nome": "Café da manhã", "custo_centavos": 500},
    "almoco": {"nome": "Almoço", "custo_centavos": 1200},
    "jantar": {"nome": "Jantar", "custo_centavos": 1000},
}


def gerar(base=BASE, saida=SAIDA):
    contagem = Counter()
    cursos = {}
    ids = set()
    with base.open(encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        obrigatorias = {"id_registro_utilizacao", "nivel_ensino", "id_curso",
                        "curso", "tipo_refeicao", "data_hora_refeicao"}
        if not obrigatorias.issubset(leitor.fieldnames or []):
            raise ValueError("O CSV não corresponde ao contrato do mock.")
        for linha in leitor:
            # Bloqueia qualquer categoria que não pertença ao mock técnico.
            nome = linha["curso"].strip()
            curso = linha["id_curso"].strip()
            refeicao = linha["tipo_refeicao"].strip()
            if (linha["nivel_ensino"] != "tecnico" or
                    not re.fullmatch(r"CURSO_TECNICO_[A-F]", nome) or
                    refeicao not in REFEICOES or not curso or curso == "__todos__"):
                raise ValueError("Registro fora do contrato sintético. Exportação interrompida.")
            registro = linha["id_registro_utilizacao"].strip()
            if not registro or registro in ids:
                raise ValueError("Identificador vazio ou duplicado na catraca.")
            ids.add(registro)
            if curso in cursos and cursos[curso] != nome:
                raise ValueError("Identificador com mais de um curso.")
            cursos[curso] = nome
            data = datetime.fromisoformat(linha["data_hora_refeicao"]).date().isoformat()
            # Mantém o alvo do MVP E07: todos os acessos registrados,
            # incluindo tentativas negadas no mock, sem imputar zeros.
            contagem[data, curso, refeicao] += 1
    if not contagem or sum(contagem.values()) != len(ids):
        raise ValueError("Agregação vazia ou não reconciliada.")
    resultado = {
        "tipo_dados": "sintetico",
        "origem": "dados/bruto/mock/catraca_ru.csv",
        "alvo": "quantidade_acessos_registrados",
        "inicio": min(chave[0] for chave in contagem),
        "fim": max(chave[0] for chave in contagem),
        "cursos": [{"id": k, "nome": v} for k, v in sorted(cursos.items(), key=lambda p:p[1])],
        "refeicoes": [{"id": k, **v} for k, v in REFEICOES.items()],
        "registros": [[*chave, valor] for chave, valor in sorted(contagem.items())],
    }
    saida.parent.mkdir(parents=True, exist_ok=True)
    temporario = saida.with_suffix(".tmp")
    try:
        temporario.write_text(json.dumps(resultado, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        temporario.replace(saida)
    finally:
        temporario.unlink(missing_ok=True)
    print("BASE SINTÉTICA CONFIRMADA")
    print(f"Acessos agregados: {sum(contagem.values())}")
    print(f"Combinações diárias observadas: {len(contagem)}")
    print(f"Período: {resultado['inicio']} a {resultado['fim']}")
    print(f"Arquivo: {saida}")
    return resultado


if __name__ == "__main__":
    gerar()
