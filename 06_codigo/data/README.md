# Dados para reprodução

## Dados sintéticos disponíveis no repositório

| Arquivo | Conteúdo simulado |
| --- | --- |
| [`catraca_ru.csv`](catraca_ru.csv) | Registros de utilização do RU. |
| [`estudantes.csv`](estudantes.csv) | Cadastros e vínculos acadêmicos fictícios. |
| [`matriculas_componentes.csv`](matriculas_componentes.csv) | Matrículas, componentes curriculares e horários simulados. |

Os notebooks do piloto usam esses arquivos diretamente. Para regenerá-los, use o [gerador](../src/gerar_mock_diario.py) na pasta `06_codigo/`, com as dependências do projeto.

## Dados institucionais

Por segurança e para proteger informações institucionais e dados pessoais, as bases reais da UFPB e os resultados gerados com elas ficam exclusivamente no ambiente local autorizado. A publicação no repositório se limita aos arquivos sintéticos acima.

Solicite à unidade responsável da UFPB acesso autorizado à versão da extração institucional usada pela equipe. Informe que o projeto analisa registros de acesso ao Restaurante Universitário de estudantes do ensino técnico. Peça o período de referência e a identificação da versão para conferir se correspondem à execução relatada. O pacote de entrega fornece estas instruções de obtenção. A extração e os arquivos derivados ficam no ambiente local autorizado.

A partir de `06_codigo/`, crie `.dados_locais/bruto/real/` e mantenha os nomes e a compactação dos arquivos recebidos. A pasta `.dados_locais/` é de execução local e fica fora do pacote de entrega.

| Arquivo autorizado | Uso |
| --- | --- |
| `AcessoRUAluTecnico.csv.gz` | Entrada do notebook coletivo `notebooks/ru_ufpb_dados_reais.ipynb`. |
| `CursoEstruturaCurricular.csv.gz` e `Discentes.csv.gz` | Entradas adicionais do gerador opcional `src/gerar_base_acessos_ru_real.py`, junto com o arquivo de acessos. |

Consulte o [README do código](../README.md) para configurar o ambiente e executar o notebook. Guarde as cópias executadas e os resultados em `.dados_locais/processado/`, na máquina autorizada.
