# Previsão de demanda do RU/UFPB

## Sobre o projeto

Projeto acadêmico da Equipe 02 na disciplina de Aprendizagem de Máquina Supervisionada, do curso de Ciência de Dados para Negócios da UFPB. O estudo parte do contexto do Restaurante Universitário (RU) que atende o Colégio Agrícola Vidal de Negreiros (CAVN), no Campus III, em Bananeiras.

As entregas E04–E06 construíram e avaliaram um piloto com dados sintéticos. O [notebook consolidado](notebooks/ru_ufpb_dados_reais.ipynb) adapta esse trabalho aos registros institucionais de acesso de estudantes do ensino técnico.

## Problema que resolve

A quantidade de refeições a preparar precisa ser planejada antes de se conhecer o comparecimento dos estudantes. A proposta é usar o histórico para apoiar a equipe do RU nessa decisão. A tarefa é de regressão supervisionada. O objetivo é prever, na véspera, **quantos acessos serão registrados no dia seguinte por tipo de refeição e curso**.

A base real usa a contagem de linhas da extração para cada combinação de data, refeição e curso. O recorte utiliza `restaurante_campus = 3`, código predominante na base. Sua correspondência com o RU de Bananeiras é uma hipótese que depende de confirmação da UFPB. As entradas do modelo são os códigos de refeição e curso, o mês e o dia da semana.

## Tecnologias utilizadas

- **Python**, com **pandas** e **NumPy** para tratamento e análise dos dados e **scikit-learn** para os modelos e a avaliação.
- **JupyterLab**, **IPython**, **ipykernel** e **nbconvert** para executar e visualizar os notebooks.
- **Matplotlib** para gráficos e **ReportLab** para gerar os PDFs das entregas anteriores.
- **Git** e **GitHub** para versionamento e registro das contribuições. Os comandos abaixo usam PowerShell.

## Estrutura do projeto

```text
.
├── README.md
├── requirements.txt
├── CONTRIBUTING.md
├── dados/
│   ├── bruto/
│   │   ├── mock/                  # Três CSVs sintéticos versionados
│   │   └── real/                  # Extração institucional, apenas local
│   ├── processado/                # Resultados e notebooks executados, apenas locais
│   └── saidas/e06_bianca/          # Saídas sintéticas de contribuição individual
├── docs/                          # Contratos, dicionário, relatórios e contribuições
├── notebooks/
│   ├── ru_ufpb_dados_reais.ipynb    # Fluxo consolidado e demonstração local
│   ├── E04_equipe02_dados_baseline.ipynb
│   ├── E05_equipe02_pacote_a1.ipynb
│   ├── E06_equipe02_relatorio_preliminar.ipynb
│   └── individuais/               # Notebooks de contribuição individual
├── output/
│   ├── figuras/                    # Gráficos do piloto sintético
│   └── pdf/                        # Relatórios das entregas E04–E06
├── src/                           # Geradores de dados, notebooks e PDFs
└── E08_equipe02_final/             # Estrutura de montagem do ZIP final
    ├── 04_devolutiva/evidencias_extensao/
    └── 06_codigo/
```

| Entrega | Notebook | Material complementar |
| --- | --- | --- |
| E04 | [Auditoria e baselines](notebooks/E04_equipe02_dados_baseline.ipynb) | [Contrato e alvo](docs/contrato_previsao_mock.md), [dicionário](docs/dicionario_mock.md), [Canvas](docs/canvas_e04.md), [escuta](docs/memoria_escuta_e04.md), [qualidade](docs/relatorio_qualidade_e04.md) e [relatório em PDF](output/pdf/E04_equipe02_dados_baseline.pdf) |
| E05 | [Primeiro modelo e resíduos](notebooks/E05_equipe02_pacote_a1.ipynb) | [Relatório em PDF](output/pdf/E05_equipe02_pacote_a1.pdf) |
| E06 | [Comparação de modelos](notebooks/E06_equipe02_relatorio_preliminar.ipynb) | [Relatório preliminar em PDF](output/pdf/E06_equipe02_relatorio_preliminar.pdf) e [consolidação da E05 e da E06](docs/relatorio_consolidacao_e05_e06.md) |

A Entrega 8 será empacotada como `E08_equipe02_final.zip`. A montagem ainda depende dos artefatos finais e da cópia do código na tag `v1.0-final`. O [guia de obtenção dos dados](E08_equipe02_final/06_codigo/data/README.md) já está na estrutura de montagem. Os arquivos `.gitkeep` mantêm os diretórios vazios durante a preparação e ficam fora do ZIP de submissão.

## Pré-requisitos

- **Python 3.14.8**, versão usada na execução local, disponível como `python` no terminal.
- Dependências com versões fixadas em [`requirements.txt`](requirements.txt).
- Para o piloto sintético, os três CSVs em `dados/bruto/mock/` já estão no repositório. O [gerador do piloto](src/gerar_mock_diario.py) documenta como foram produzidos.
- Para o fluxo real, obtenha com a UFPB a versão autorizada de `AcessoRUAluTecnico.csv.gz` usada no projeto. Coloque o arquivo, ainda compactado, em `dados/bruto/real/`. A extração e os resultados institucionais permanecem no ambiente local autorizado.

## Variáveis de ambiente

`RU_MODO_TESTE` controla a avaliação no notebook consolidado.

| Valor | Comportamento |
| --- | --- |
| `preparo` (padrão) | Executa até a validação de 2025. |
| `observados` | Executa a validação, o teste retrospectivo nas combinações observadas e a demonstração local. |
| `cobertura_confirmada` | Requer a tabela institucional validada em `dados/processado/cobertura_ru_real.csv`. Colunas `data`, `id_tipo_refeicao`, `id_curso`, `aberto` e `extracao_completa`. Use o formato AAAA-MM-DD nas datas e sim ou não nos indicadores. |

## Como executar

Na raiz do repositório, crie o ambiente e instale as dependências.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Notebook consolidado com dados reais

Com a extração autorizada no local indicado acima, execute todas as células e salve a cópia com resultados na pasta local.

```powershell
$env:RU_MODO_TESTE = 'observados'
.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute notebooks/ru_ufpb_dados_reais.ipynb --output ru_ufpb_dados_reais.revisao_final.executado.ipynb --output-dir dados/processado --ExecutePreprocessor.timeout=180
```

Para visualizar as tabelas e o gráfico, inicie o JupyterLab com `.\.venv\Scripts\python.exe -m jupyterlab` e abra a cópia em `dados/processado/`. O relatório HTML da revisão local fica em `dados/processado/relatorio_final_ru_ufpb.html`, quando disponível.

O [gerador da base agregada](src/gerar_base_acessos_ru_real.py) é opcional. Ele lê também `CursoEstruturaCurricular.csv.gz` e `Discentes.csv.gz` e grava `dados/processado/base_acessos_ru_real.csv`. Essa base agrega todos os códigos de restaurante da extração. O notebook consolidado lê diretamente o arquivo bruto e aplica seu próprio recorte antes de agregar.

### Piloto com dados sintéticos

Execute a E04 para reproduzir a auditoria e os baselines ou a E06 para reproduzir a comparação do piloto. Os comandos usam os arquivos já versionados e guardam as cópias executadas em `dados/processado/`.

```powershell
.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute notebooks/E04_equipe02_dados_baseline.ipynb --output E04_equipe02_dados_baseline.executado.ipynb --output-dir dados/processado --ExecutePreprocessor.timeout=180
.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute notebooks/E06_equipe02_relatorio_preliminar.ipynb --output E06_equipe02_relatorio_preliminar.executado.ipynb --output-dir dados/processado --ExecutePreprocessor.timeout=1800
```

Os geradores dos relatórios históricos em PDF estão em [`src/`](src/). Eles usam os relatórios em Markdown de `docs/`.

## Como executar os testes

As verificações implementadas ficam nas células dos notebooks. A execução completa da E04 audita chaves, ausências, contagens e cobertura do piloto e mede os baselines na validação. O notebook real reconcilia a contagem com a extração e verifica a unicidade das chaves, a ordem das partições, a grade de previsão e as linhas usadas na comparação.

Para repetir a validação do notebook real, troque `observados` por `preparo` no comando acima. A comparação usa treino de março de 2023 a junho de 2025 e validação de julho a dezembro de 2025. A busca de hiperparâmetros usa três dobras cronológicas dentro do treino, com codificação ajustada em cada dobra e semente `2026` nos modelos aleatórios. O teste retrospectivo, executado em `observados`, cobre janeiro a outubro de 2026 e usa as abordagens selecionadas antes de consultar os alvos desse período.

## Demonstração

Na seção **Demonstração local** do notebook real, o exemplo prevê os acessos de **15/09/2026** para uma dupla de refeição e curso conhecida no histórico. A saída mostra a estimativa pela média histórica por dia da semana, a explicação do valor e a previsão do Random Forest como comparação. Para consultar outra combinação, execute a cópia local em ordem no JupyterLab e ajuste a data e os códigos na célula de demonstração.

Na comparação real, o Random Forest teve o menor **MAE** na validação. A média histórica por curso, refeição e dia da semana teve o menor MAE no teste retrospectivo. O **MAE** mede o erro absoluto médio e o **RMSE** dá mais peso a erros grandes. Ambos são expressos em acessos por combinação avaliada. Os valores, os erros por curso e refeição e o gráfico de resíduos aparecem na cópia executada localmente.

No **piloto sintético da E06**, o Ridge estimou **3,71 refeições** para o almoço do curso técnico fictício A em 01/01/2025, com **1 refeição** no registro simulado. Na validação sintética de 2025, a comparação foi a seguinte, em refeições por combinação de data, refeição e curso.

| Abordagem | MAE | RMSE |
| --- | ---: | ---: |
| Ridge | **1,703** | **2,238** |
| Random Forest | 1,859 | 2,604 |
| Árvore de decisão | 1,883 | 2,488 |
| D-7 proposto | 2,139 | 2,951 |
| Média do treino | 2,667 | 3,238 |

## Limitações conhecidas

- **Alvo e recorte.** A extração mede acessos registrados. A equivalência com refeições servidas, o significado de cada linha e a identificação do restaurante pelo código `3` precisam de confirmação institucional.
- **Cobertura.** A avaliação real considera combinações com registro e previsão. Para interpretar uma ausência como zero ou avaliar o total do RU, é preciso confirmar abertura, cursos ativos e completude da extração.
- **Operação.** O horário de decisão, o prazo de disponibilidade dos registros, a capacidade, os custos de falta e sobra e a regra de planejamento do RU ainda precisam de confirmação. O D-7 foi estudado como referência em uma análise de sensibilidade com pares observados. A saída atual apoia a discussão de planejamento, com decisões de produção e subsídios a cargo da gestão.
- **Piloto sintético.** Os resultados da E04–E06 refletem as regras da simulação. Uma contribuição da E05 consultou o teste sintético de 2026. A E06 concentrou sua comparação na validação de 2025.
- **Validação externa.** A escuta inicial e as fontes documentais orientaram o recorte. A sessão de validação do protótipo e a devolutiva da entrega final têm registros próprios, ainda pendentes no repositório.

## Autores

| Integrante | Contribuição documentada |
| --- | --- |
| Letícia Braz | Coordenação, consolidação dos notebooks coletivos, implementação da árvore e do Random Forest na E06 e integração do fluxo com dados reais. |
| Bianca Lavine | Preparação da base, validação temporal e comparação do baseline D-7 com Ridge na E06. |
| Kaio Vitor | Funções de análise de erros e documentação da proposta de produto, dos riscos e dos grupos analisados na E06. |
| Maria Dionila | Baselines, Ridge e correção da divisão da validação cruzada por datas inteiras na E05. |

Os [notebooks individuais](notebooks/individuais/README.md), os [registros das contribuições](docs/entregas/) e o histórico de commits detalham a autoria. A declaração de uso de IA está no notebook consolidado.
