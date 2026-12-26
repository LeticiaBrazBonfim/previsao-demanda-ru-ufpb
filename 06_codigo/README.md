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

## Estrutura da Entrega 8

A raiz do repositório corresponde à pasta da Entrega 8. Os nomes abaixo seguem o guia da disciplina.

| Caminho | Situação nesta versão |
| --- | --- |
| `00_LEIA-ME.pdf` | Pendente de montagem com a lista do conteúdo final, o link do repositório e a tag. |
| `01_relatorio_final.pdf` | Pendente da versão técnica final. Há um relatório preliminar da E06 e um HTML de revisão local. |
| `02_model_card.pdf` | Pendente da versão atualizada e datada. |
| `03_slides_demo_day.pdf` | Pendente da versão dos slides enviada para o Demo Day. |
| `04_devolutiva/matriz_feedback.pdf` e `04_devolutiva/devolutiva.pdf` | Pendentes dos documentos de feedback e devolutiva. |
| [`04_devolutiva/evidencias_extensao/`](../04_devolutiva/evidencias_extensao/) | Pasta preparada para os registros datados. |
| `05_contribuicoes.pdf` | Pendente dos registros finais por integrante. As contribuições anteriores estão no [histórico](notebooks/individuais/README.md) e nos [registros das entregas](notebooks/materiais/docs/entregas/). |
| `06_codigo/` | Código e materiais disponíveis neste checkout. A tag `v1.0-final` ainda precisa ser criada para a entrega. |

### Conteúdo de `06_codigo/`

```text
.
├── README.md
├── requirements.txt
├── src/                           # Geradores de dados, notebooks e PDFs
├── notebooks/
│   ├── ru_ufpb_dados_reais.ipynb    # Fluxo consolidado e demonstração local
│   ├── E04_equipe02_dados_baseline.ipynb
│   ├── E05_equipe02_pacote_a1.ipynb
│   ├── E06_equipe02_relatorio_preliminar.ipynb
│   ├── individuais/               # Notebooks das contribuições individuais
│   └── materiais/                 # Contratos, relatórios e resultados arquivados de E04–E06
├── app/                           # Destino do MVP a integrar
└── data/
    ├── README.md                  # Origem dos arquivos e acesso autorizado aos dados reais
    ├── catraca_ru.csv
    ├── estudantes.csv
    └── matriculas_componentes.csv
```

| Entrega | Notebook | Material complementar |
| --- | --- | --- |
| E04 | [Auditoria e baselines](notebooks/E04_equipe02_dados_baseline.ipynb) | [Contrato e alvo](notebooks/materiais/docs/contrato_previsao_mock.md), [dicionário](notebooks/materiais/docs/dicionario_mock.md), [Canvas](notebooks/materiais/docs/canvas_e04.md), [escuta](notebooks/materiais/docs/memoria_escuta_e04.md), [qualidade](notebooks/materiais/docs/relatorio_qualidade_e04.md) e [relatório em PDF](notebooks/materiais/output/pdf/E04_equipe02_dados_baseline.pdf) |
| E05 | [Primeiro modelo e resíduos](notebooks/E05_equipe02_pacote_a1.ipynb) | [Relatório em PDF](notebooks/materiais/output/pdf/E05_equipe02_pacote_a1.pdf) |
| E06 | [Comparação de modelos](notebooks/E06_equipe02_relatorio_preliminar.ipynb) | [Relatório preliminar em PDF](notebooks/materiais/output/pdf/E06_equipe02_relatorio_preliminar.pdf) e [consolidação da E05 e da E06](notebooks/materiais/docs/relatorio_consolidacao_e05_e06.md) |

A área de execução `.dados_locais/` fica dentro de `06_codigo/` no ambiente de trabalho e fora do pacote de entrega. As regras de integração estão no [guia de contribuição](../.github/CONTRIBUTING.md).

As pastas em preparação contêm um `.gitkeep` para aparecerem no GitHub até receberem os arquivos da entrega.

## Pré-requisitos

- **Python 3.14.8**, versão usada na execução local, disponível como `python` no terminal.
- Dependências com versões fixadas em [`requirements.txt`](requirements.txt).
- Os três CSVs sintéticos estão em [`data/`](data/README.md) e podem ser usados diretamente no piloto.
- Por segurança, os dados reais e seus resultados ficam somente no ambiente local autorizado. O [guia de obtenção](data/README.md) explica como solicitar a extração da UFPB e colocá-la em `.dados_locais/bruto/real/`.

## Variáveis de ambiente

`RU_MODO_TESTE` controla a avaliação no notebook consolidado.

| Valor | Comportamento |
| --- | --- |
| `preparo` (padrão) | Executa até a validação de 2025. |
| `observados` | Executa a validação, o teste retrospectivo nas combinações observadas e a demonstração local. |
| `cobertura_confirmada` | Requer a tabela institucional validada em `.dados_locais/processado/cobertura_ru_real.csv`. Colunas `data`, `id_tipo_refeicao`, `id_curso`, `aberto` e `extracao_completa`. Use o formato AAAA-MM-DD nas datas e sim ou não nos indicadores. |

## Como executar

Execute os comandos a partir de `06_codigo/`. Em uma instalação nova, crie o ambiente virtual nessa pasta.

```powershell
python -m venv .venv
$pythonProjeto = '.\.venv\Scripts\python.exe'
& $pythonProjeto -m pip install -r requirements.txt
```

Se o checkout já tiver o ambiente virtual na raiz do repositório, use `$pythonProjeto = '..\.venv\Scripts\python.exe'`.

### Notebook consolidado com dados reais

Inicie o kernel em `06_codigo/` ou em uma subpasta. O notebook sobe até encontrar `requirements.txt` e `data/README.md` na mesma pasta, inclusive em uma cópia exportada sem Git. A extração autorizada continua em `.dados_locais/bruto/real/`, relativa a essa raiz.

Com a extração autorizada no local indicado acima, execute todas as células e salve a cópia com resultados na pasta local.

```powershell
$env:RU_MODO_TESTE = 'observados'
& $pythonProjeto -m nbconvert --to notebook --execute notebooks/ru_ufpb_dados_reais.ipynb --output ru_ufpb_dados_reais.revisao_final.executado.ipynb --output-dir .dados_locais/processado --ExecutePreprocessor.timeout=180
```

Para visualizar as tabelas e o gráfico, inicie o JupyterLab com `& $pythonProjeto -m jupyterlab --ContentsManager.allow_hidden=True` e abra a cópia em `.dados_locais/processado/`. O relatório HTML da revisão local fica em `.dados_locais/processado/relatorio_final_ru_ufpb.html`, quando disponível.

O [gerador da base agregada](src/gerar_base_acessos_ru_real.py) é opcional. Ele lê também `CursoEstruturaCurricular.csv.gz` e `Discentes.csv.gz` e grava `.dados_locais/processado/base_acessos_ru_real.csv`. O CSV contém uma linha por combinação observada de data, código de restaurante (`restaurante_campus`), tipo de refeição e curso e inclui todos os códigos de restaurante da extração. O notebook consolidado lê diretamente o arquivo bruto e aplica seu próprio recorte antes de agregar.

### Piloto com dados sintéticos

Execute a E04 para reproduzir a auditoria e os baselines ou a E06 para reproduzir a comparação do piloto. Os notebooks leem os CSVs em `data/` e gravam as cópias executadas em `.dados_locais/processado/`. Para recriar os três CSVs sintéticos, execute `& $pythonProjeto src/gerar_mock_diario.py`.

```powershell
& $pythonProjeto -m nbconvert --to notebook --execute notebooks/E04_equipe02_dados_baseline.ipynb --output E04_equipe02_dados_baseline.executado.ipynb --output-dir .dados_locais/processado --ExecutePreprocessor.timeout=180
& $pythonProjeto -m nbconvert --to notebook --execute notebooks/E06_equipe02_relatorio_preliminar.ipynb --output E06_equipe02_relatorio_preliminar.executado.ipynb --output-dir .dados_locais/processado --ExecutePreprocessor.timeout=1800
```

Para reconstruir os PDFs históricos a partir dos relatórios em Markdown de [`notebooks/materiais/docs/`](notebooks/materiais/docs/), execute `& $pythonProjeto src/gerar_relatorio_pdf_e04.py` e `& $pythonProjeto src/gerar_relatorios_pdf_e05_e06.py`.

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
| Letícia Braz | Participação nas primeiras entregas do projeto, revisão do material da equipe, manutenção do repositório e consolidação dos documentos. |
| Bianca Lavine | Preparação da base, validação temporal e comparação do baseline D-7 com Ridge na E06. |
| Kaio Vitor | Funções de análise de erros e documentação da proposta de produto, dos riscos e dos grupos analisados na E06. |
| Maria Dionila | Baselines, Ridge e correção da divisão da validação cruzada por datas inteiras na E05. |

Os [notebooks individuais](notebooks/individuais/README.md), os [registros das contribuições](notebooks/materiais/docs/entregas/) e o histórico de commits detalham a autoria. A declaração de uso de IA está no notebook consolidado.
