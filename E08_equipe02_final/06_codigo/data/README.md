# Obtenção dos dados para reprodução

Solicite à unidade responsável da UFPB acesso autorizado à versão da extração institucional usada pela equipe. Informe que o projeto analisa registros de acesso ao Restaurante Universitário de estudantes do ensino técnico. Peça o período de referência e a identificação da versão para conferir se correspondem à execução relatada. O pacote de entrega fornece estas instruções de obtenção. A extração e os arquivos derivados ficam no ambiente local autorizado.

A partir da pasta `06_codigo/` descompactada, crie `dados/bruto/real/` e mantenha os nomes e a compactação dos arquivos recebidos.

| Arquivo autorizado | Uso |
| --- | --- |
| `AcessoRUAluTecnico.csv.gz` | Entrada do notebook coletivo `notebooks/ru_ufpb_dados_reais.ipynb`. |
| `CursoEstruturaCurricular.csv.gz` e `Discentes.csv.gz` | Entradas adicionais do gerador opcional `src/gerar_base_acessos_ru_real.py`, junto com o arquivo de acessos. |

Consulte o README de `06_codigo/` para configurar o ambiente e executar o notebook. Guarde as cópias executadas e os resultados em `dados/processado/`, na máquina autorizada.
