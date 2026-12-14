# Contribuição individual — Entrega 8

**Integrante:** Kaio Vitor
**GitHub:** kaiovitormr
**Equipe:** 02 — Ciência de Dados para Negócios, UFPB
**Data de revisão:** 08/12/2026
**Destinação:** texto-base individual para 05_contribuicoes.pdf

## Minha contribuição

Na Entrega 6, desenvolvi minha análise de erros no notebook individual, com funções de cálculo e comparação de MAE, RMSE, viés, subestimações e superestimações, além de examinar diferenças entre cursos e refeições. Essa análise não equivale ao treinamento nem à seleção dos modelos oficiais da equipe.

Na Entrega 7, desenvolvi o MVP RU Analytics. Implementei a interface em HTML, CSS e JavaScript, os filtros de consulta, a apresentação das estimativas, o tratamento da ausência de histórico e os mecanismos de geração e validação dos dados. Também trabalhei na identidade visual e na responsividade. Corrigi, após a revisão da equipe, a divergência entre os caminhos de geração e validação do JSON real, e esclareci a metodologia utilizada pela interface.

Preparei o repositório independente da demonstração sintética e realizei a publicação no Render, sem disponibilizar os dados institucionais reais. A aplicação pública ficou acessível pelo endereço https://ruanalytics.onrender.com/.

Na Entrega 8, reorganizei o produto em dois painéis: Dados Históricos, em azul, e Previsão do Próximo Dia, em verde. Implementei o filtro de curso compartilhado, o calendário histórico e os agrupamentos por dia, mês, trimestre e ano. Após o feedback da equipe, ajustei os indicadores e detalhamentos por curso e refeição para somarem todo o intervalo do calendário original, sem um seletor extra ou gráficos repetidos por período. O agrupamento altera apenas o gráfico temporal. Também ordenei os detalhamentos por valor monetário decrescente e mantive o gráfico “Valor Total (R$)” em ordem cronológica, com a previsão diária ao final. A previsão não muda ao alterar o intervalo ou o agrupamento histórico.

Também preparei a execução local com dados reais, em uma pasta ignorada pelo Git. O processo de agregação foi executado e reconciliado com sucesso. Mantive os dados reais e derivados separados da demonstração pública.

Por fim, organizei a documentação da aplicação, o registro dos testes, as orientações de reprodução e o texto sobre produto e funcionamento para integração ao relatório coletivo.

## Evidências e commits

| Atividade | Referência |
|---|---|
| Análise individual da E06 | 06_codigo/notebooks/individuais/entrega-06-kaiovitormr.ipynb e 06_codigo/notebooks/materiais/docs/entregas/entrega-06-kaiovitormr.md, branch entrega-06-kaiovitormr; commit 4f19f76 |
| Implementação inicial da E07 | Repositório acadêmico, commit [35b01d5](https://github.com/LeticiaBrazBonfim/previsao-demanda-ru-ufpb/commit/35b01d5), feat(mvp): implementa RU Analytics para entrega 07 |
| Correção do validador real e documentação E07 | 06_codigo/src/validar_mvp.py e 06_codigo/app/README.md; commit 6b7998c |
| Revisão intermediária do agrupamento | Repositório independente de publicação, commit [beaeb11](https://github.com/kaiovitormr/ru-analytics-mvp/commit/beaeb11), fix(mvp): agrupa detalhamentos pelo calendario original |
| Preparação real local e atualização do MVP no repositório acadêmico | 06_codigo/src/preparar_mvp_real_local.py, 06_codigo/src/gerar_historico_mvp.py e 06_codigo/app/; commits da5819c, 0dd59ef e 377cbbc |
| Documentação da Entrega 8 | 06_codigo/notebooks/materiais/docs/documentacao_mvp_e08.md, 06_codigo/notebooks/materiais/docs/secao_produto_e_funcionamento.md, 06_codigo/notebooks/materiais/docs/entregas/entrega-08-kaiovitormr.md e 06_codigo/app/README.md; commit da5819c |

Os dois commits identificados pertencem a repositórios diferentes. A referência da publicação não substitui o commit correspondente no repositório acadêmico. 

## Resultados e revisão

- Validação matemática da versão anterior: 196 médias sintéticas e 436 médias reais aprovadas.
- Geração do histórico sintético atualizado: agregação reconciliada.
- Conferência local da correção final em 07/12/2026: 32 cenários de filtros, totais invariáveis ao trocar o agrupamento, previsão independente do histórico, ordenação monetária e título do gráfico. SHA e publicação finais a confirmar.
- Preparação da base interna real: reconciliação concluída. Não se afirma validação integral da interface real sem registro específico.
- O uso de média histórica na interface não representa execução de Ridge ou Random Forest, nem garantia de precisão futura.

Este registro técnico foi preparado antes do Demo Day de 10/12. A matriz de feedback e o registro de extensão da E8 documentam as atividades de encerramento.

## Uso de inteligência artificial

Utilizei o ChatGPT como apoio no desenvolvimento da interface, na elaboração de código, na documentação, nos testes e na criação da imagem ilustrativa. A revisão e a integração das contribuições são de responsabilidade da equipe.
