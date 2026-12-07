
# RU Analytics

MVP desenvolvido pela Equipe 02 do curso de Ciência de
Dados para Negócios da Universidade Federal da Paraíba
(UFPB).

## Objetivo

Apoiar o planejamento operacional do Restaurante
Universitário por meio da previsão de acessos registrados
de estudantes dos cursos técnicos.

## Funcionalidades

- Seleção da data da previsão.
- Seleção do curso técnico.
- Seleção do tipo de refeição.
- Consulta consolidada de cursos e refeições.
- Apresentação interativa da demanda estimada.
- Explicação da metodologia utilizada em cada previsão.
- Interface responsiva.

## Metodologia

O MVP utiliza a média histórica dos acessos registrados
para o mesmo dia da semana, considerando o curso técnico
e o tipo de refeição selecionados pelo usuário.

Quando não existe histórico específico para aquele dia,
o sistema utiliza a média histórica geral da combinação.
Na ausência de histórico suficiente, informa que não
é possível realizar a estimativa.

Durante a Entrega 06, foram avaliados diferentes modelos,
incluindo Ridge, Random Forest, Árvore de Decisão e
métodos de referência (baselines). O Ridge foi selecionado
na avaliação registrada naquela entrega.

Para esta versão do MVP, optou-se pela média histórica
por sua simplicidade, facilidade de interpretação e
compatibilidade com a hospedagem estática.

A interface não executa o Ridge nem o Random Forest.
As estimativas são obtidas a partir das médias previamente
calculadas em Python e armazenadas em formato JSON.

A escolha metodológica do MVP não implica superioridade
preditiva sobre os demais modelos avaliados.

## Tecnologias utilizadas

- Python
- Pandas
- HTML5
- CSS3
- JavaScript
- JSON
- Git e GitHub

## Estrutura do MVP

- index.html: estrutura da interface.
- styles.css: identidade visual e responsividade.
- app.js: lógica das previsões e interatividade.
- medias-demo.json: médias históricas sintéticas.
- assets/: recursos visuais.

## Executar localmente

A partir da raiz do repositório, execute:

    python -m http.server 8000 --bind 127.0.0.1 --directory mvp

Acesse:

    http://127.0.0.1:8000

## Validação

As 196 médias da base sintética foram verificadas
independentemente a partir dos registros originais,
sem divergências nos cálculos.

Também foram testados os três cenários de funcionamento:

- Histórico específico disponível.
- Utilização da média histórica geral.
- Histórico insuficiente.

## Privacidade dos dados

A versão pública utiliza exclusivamente dados sintéticos.

Dados institucionais reais e informações derivadas deles
permanecem restritos ao ambiente local autorizado.

## Limitações

- As previsões representam estimativas, não garantias.
- Acessos registrados não representam necessariamente
  refeições servidas ou estudantes distintos.
- O modelo considera apenas o histórico disponível.
- Dias sem registros não são preenchidos com zeros.
- A base sintética possui três tipos de refeição.
- A previsão não confirma a abertura ou capacidade do RU.
- A validação matemática não representa uma medida de
  precisão preditiva em dados futuros.

## Uso de inteligência artificial

O ChatGPT foi utilizado como ferramenta de apoio ao
desenvolvimento da interface, implementação de código,
documentação e elaboração dos testes.

A imagem do cabeçalho é ilustrativa e foi gerada por
inteligência artificial.

## Aviso

Este MVP é um projeto acadêmico e não constitui um
sistema oficial da UFPB.

## Versão

MVP 1.0