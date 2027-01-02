# robot-test-template

[![CI - Robot Framework & Pytest](https://github.com/sthefanyricardo/robot-test-template/actions/workflows/ci.yml/badge.svg)](https://github.com/sthefanyricardo/robot-test-template/actions/workflows/ci.yml)
[![Portal de Evidências QA](https://img.shields.io/badge/GitHub%20Pages-Portal%20de%20Evid%C3%AAncias%20QA-217346?logo=githubpages&logoColor=white)](https://sthefanyricardo.github.io/robot-test-template/)

Projeto prático e guia de referência em **Robot Framework** para **testes orientados a dados (Data-Driven Testing — DDT)** cobrindo três frentes complementares:

- **Testes Web E2E** com **Browser Library (Playwright)** contra o e-commerce demo [SauceDemo](https://www.saucedemo.com/) (autenticação, carrinho e checkout);
- **Testes de API REST & Contrato** com **RequestsLibrary + JSON Schema** contra a API pública [JSONPlaceholder](https://jsonplaceholder.typicode.com/) (operações CRUD, cenários negativos `404` e manipulação de JSON tipado sem `Format String`/`Replace String`);
- **Testes Unitários offline** com **`pytest`** validando os helpers Python de manipulação de planilhas, JSON e modificadores de execução.

O objetivo do repositório é comparar lado a lado a evolução desde os recursos nativos de **Test Template** e **DataDriver** (`test_template/`) até arquiteturas customizadas em **Python puro** com dicionários, leitura/escrita de planilhas multi-abas e geração dinâmica via **`--prerunmodifier`** (`test_template_customized/`).

| Camada | Alvo | Stack Principal | Abordagens Demonstradas |
| :--- | :--- | :--- | :--- |
| **Web E2E** (`tests/web/`) | [SauceDemo](https://www.saucedemo.com/) | `Browser` (Playwright), `DataDriver`, `openpyxl` | `Test Template` (suíte + `[Template] NONE`, inline), CSV, XLSX, Planilha multi-abas (`FOR` e `--prerunmodifier`) |
| **API REST** (`tests/api/`) | [JSONPlaceholder](https://jsonplaceholder.typicode.com/) | `RequestsLibrary`, `DataDriver`, `jsonschema` | `Test Template` (suíte + `[Template] NONE`, inline), JSON nativo, Payload Base + Overrides, `404` + JSON Schema, `FOR` e `--prerunmodifier` |
| **Unitários** (`unit_tests/`) | `libs/*.py` | `pytest`, `openpyxl`, `jsonschema` | Validação offline de helpers de JSON, planilhas multi-abas (incl. `FileLock` e estilos), `SuiteVisitor` e gerador do portal |

## Abordagens e Tipos de Testes Realizados

### 1. Test Template e DataDriver (`tests/web/test_template/`)

Focado em **testes funcionais E2E de autenticação** (cenários positivos e negativos: login válido, usuário bloqueado, senha incorreta, usuário inexistente e campos obrigatórios em branco):

- **`login_template_suite.robot`:** `Test Template` aplicado na suíte inteira (1 caso de teste por cenário no relatório) combinado com `[Template]    NONE` para manter um teste convencional positivo na mesma suíte.
- **`login_template_inline.robot`:** mistura teste convencional com `[Template]` inline executando múltiplas combinações de dados dentro de um único teste (com continuação automática em caso de falha).
- **`login_template_csv.robot`:** leitura de massa externa em **`.csv`** com `robotframework-datadriver`.
- **`login_template_xlsx.robot`:** leitura de massa externa em **Excel (`.xlsx`)** com seleção de aba (`sheet_name`) e atribuição dinâmica de `[Tags]` por linha.

### 2. Planilha Multi-abas com Python Puro (`tests/web/test_template_customized/`)

Focado em **testes funcionais E2E de jornada completa de compra** (login, ordenação de produtos, inclusão de 1 ou 2 itens no carrinho e checkout — cobrindo cenários positivos de compra simples/múltipla e cenário negativo de CEP obrigatório), **sem usar `Test Template` nem `DataDriver`**:

- Planilha estruturada em 4 abas carregadas como **dicionários** (`Resumo`, `Ambiente`, `URLs` e `Parametros`), com filtro `executar=SIM/NAO`, múltiplos inputs por massa e **gravação dinâmica de outputs variáveis** (criando colunas automaticamente pelo cabeçalho) + auditoria (`resultado`, `data_execucao`, `tempo_segundos`, `mensagem_erro`) em cópia de saída dentro de `results/`.
- **Padronização visual semântica no Excel (`.xlsx`):** cores distintas por objetivo (Azul = inputs, Verde = outputs dinâmicos e auditoria, Laranja = controle no `Resumo`, Roxo = `Ambiente`, Azul-petróleo = `URLs`, Cinza-ardósia = metadados DataDriver), badges de status (`PASS`/`FAIL`/`SIM`/`NAO`), bordas, zebra, painéis congelados (`A2`/`B2`) e auto-ajuste automático de largura mesmo nas colunas criadas em tempo de execução.
- **`checkout_planilha_for.robot`:** orquestração via laço **`FOR` + `TRY / EXCEPT / FINALLY`** com `Run Keyword And Continue On Failure`.
- **`checkout_planilha_prerun.robot`:** geração dinâmica de **1 Test Case independente por massa** via **`--prerunmodifier` (`SuiteVisitor`)** em Python, usando `${TEST STATUS}` e `${TEST MESSAGE}` nativos no `Test Teardown`.

### 3. Testes de API REST Data-Driven com JSON Tipado (`tests/api/`)

Focado em **testes automatizados de API REST** (`POST /posts`, `GET /posts/{id}`, `PUT /posts/{id}` e `DELETE /posts/{id}`) contra a API pública [JSONPlaceholder](https://jsonplaceholder.typicode.com/), substituindo manipulação textual (`Format String` / `Replace String`) pelo padrão **Payload Base + Overrides Tipados + Remoção de Campos**, seguindo a mesma divisão de `web/`:

- Preserva **múltiplos tipos nativos JSON** (`str`, `int`, `float`, `bool`, `list`, objeto aninhado `dict` e `null`), permite alterar campos aninhados via *dot-notation* (`data.specs.ramGb`) e remover chaves dinamicamente (`remove_fields`) sem duplicar templates nem keywords.
- **`tests/api/test_template/`** (abordagens nativas e `DataDriver`):
  - **`objetos_api_suite.robot`:** `Test Template` aplicado na suíte inteira + cenário convencional com **`[Template]    NONE`** executando ciclo completo `POST → GET → PUT → DELETE` via `crud_objetos.json` (com validação de contrato JSON Schema).
  - **`objetos_api_inline.robot`:** teste convencional de sucesso executado **somente 1 vez** + `[Template]` inline variando tipos de dados no mesmo arquivo.
  - **`objetos_api_template_json.robot`:** `Test Template` + `DataDriver` lendo massa diretamente em `.json` (1 Test Case independente por cenário no relatório).
  - **`objetos_api_contrato_negativo.robot`:** cenários negativos reais **`404 Not Found`** (ID inexistente, `0`, `-1`, alfanumérico) + validação de contrato **JSON Schema** via `DataDriver`.
- **`tests/api/test_template_customized/`** (orquestração customizada em Python puro):
  - **`objetos_api_custom_json.robot`:** mesma keyword reutilizada via `FOR` + `Run Keyword And Continue On Failure` lendo `.json` livre (respeitando filtro `executar: true/false`).
  - **`objetos_api_prerun_json.robot`:** geração dinâmica de **1 Test Case independente por cenário ativo do `.json`** via **`--prerunmodifier` (`SuiteVisitor`)** em Python (`gerador_cenarios_api.py`).

### 4. Testes Unitários das Libs Python (`unit_tests/`)

Suíte offline em **`pytest`** validando os 5 módulos de `libs/` sem depender de navegador ou rede:

- **`test_json_payload_helper.py`:** overrides aninhados, preservação estrita de tipos (`bool` vs `int` vs `str`), remoção de chaves, JSON Schema e filtros de cenários.
- **`test_planilha_massas.py`:** cópia de planilha, abas chave/valor, filtro `executar=SIM/NAO`, gravação dinâmica de outputs variáveis, auditoria na aba `Resumo`, escrita concorrente com `FileLock`/`PABOTEXECUTIONPOOLID` e padronização visual semântica (cores, bordas, badges e auto-largura).
- **`test_prerun_modifiers.py`:** geração dinâmica de `TestCase` via `SuiteVisitor` em `gerador_massas.py` e `gerador_cenarios_api.py`.
- **`test_gerar_index_pages.py`:** consolidação de múltiplos `output.xml`, cálculo de métricas, listagem de planilhas `.xlsx`, galeria de screenshots e geração de `index.html` + `.nojekyll`.

### Boas Práticas Aplicadas

- **Arquitetura em camadas (DRY + SRP):** camada Python isolada na raiz (`libs/` + `unit_tests/`) e camada Robot separada em `resources/` (`common/`, `pages/`, `keywords/`, `data/`) + `tests/` (`web/`, `api/`).
- **Imports padronizados e sem caminhos relativos frágeis:** todos os arquivos `.robot` e `.resource` utilizam `${EXECDIR}/resources/...` e variáveis semânticas centralizadas em `paths.resource` (zero `../`).
- **Isolamento de sessão por teste (Web):** navegador aberto 1 vez por suíte (`Suite Setup`/`Teardown`) e contexto isolado por teste (`New Context` + `New Page` / `Close Context` no `Test Setup`/`Teardown`).
- **Prevenção de falsos positivos e evidências:** fechamento e verificação `detached` do alerta de erro entre iterações e captura de screenshots (`Take Screenshot`) embutidos automaticamente no `log.html`.
- **Qualidade de contrato (API) e confiabilidade das libs:** validação de tipos estritos + JSON Schema (Draft 2020-12) nas respostas HTTP e cobertura unitária offline em `pytest` para todas as bibliotecas Python.
- **Padronização automática de estilo:** `.editorconfig`, `.gitattributes` (padronizando `LF`) e `robotframework-robocop` (linter `robocop check` + formatador `robocop format` configurados no `pyproject.toml`).
- **Performance e Esteira CI/CD:** Argument Files (`args/*.args`), execução paralela com **`pabot`** (incluindo escrita concorrente segura em `.xlsx` com **`FileLock`**), workflow do **GitHub Actions** (`.github/workflows/ci.yml`) e publicação automática de um **Portal de Evidências no GitHub Pages** (`index.html` com métricas, `report.html`, `log.html`, planilhas `.xlsx` e galeria de screenshots).

## Estrutura do Projeto

```text
robot-test-template/
├── .github/
│   └── workflows/
│       └── ci.yml                                      # Esteira GitHub Actions (Robocop, Pytest, Pabot e GitHub Pages)
├── args/
│   ├── all.args                                        # Perfil para rodar todas as suítes (excluindo prerun_molde)
│   ├── prerun_web.args                                 # Perfil --prerunmodifier da suíte Web de planilha multi-abas
│   └── prerun_api.args                                 # Perfil --prerunmodifier da suíte API em JSON livre
├── libs/
│   ├── json_payload_helper.py                          # Helper Python: overrides tipados, remoção e validação de tipos/Schema
│   ├── gerador_cenarios_api.py                         # Pre-run modifier (SuiteVisitor) para cenários de API em .json
│   ├── planilha_massas.py                              # Leitura/escrita multi-abas, FileLock e formatação semântica Excel
│   ├── gerador_massas.py                               # Pre-run modifier (SuiteVisitor) para gerar testes por massa
│   └── gerar_index_pages.py                            # Gerador do portal index.html (GitHub Pages) com relatórios e prints
├── resources/
│   ├── common/
│   │   ├── libraries.resource                          # Bibliotecas padrão e customizadas centralizadas
│   │   ├── paths.resource                              # Mapeamento centralizado de caminhos de massas e resultados
│   │   ├── base_api.resource                           # Configuração da sessão HTTP e helpers de API
│   │   └── base_web.resource                           # Configuração do navegador e hooks Web (Setup/Teardown)
│   ├── data/
│   │   ├── arq_csv/
│   │   │   └── login_invalido.csv                      # Massa externa em CSV (DataDriver)
│   │   ├── arq_json/
│   │   │   ├── schemas/
│   │   │   │   ├── objeto_criado_schema.json           # JSON Schema do contrato POST 201
│   │   │   │   ├── post_existente_schema.json          # JSON Schema do contrato GET 200
│   │   │   │   └── erro_nao_encontrado_schema.json     # JSON Schema do contrato GET 404
│   │   │   ├── objeto_base.json                        # Payload molde tipado (str, int, float, bool, list, dict, null)
│   │   │   ├── crud_objetos.json                       # Cenários nomeados em JSON para testes convencionais CRUD
│   │   │   ├── cenarios_objetos_datadriver.json        # Massa JSON no formato nativo do DataDriver
│   │   │   ├── cenarios_objetos_custom.json            # Massa JSON livre para execução via FOR e --prerunmodifier
│   │   │   └── cenarios_api_negativos.json             # Massa JSON negativa (404) para DataDriver
│   │   └── arq_xlsx/
│   │       ├── login_invalido.xlsx                     # Massa externa em Excel (DataDriver)
│   │       └── massa_checkout_saucedemo.xlsx           # Planilha multi-abas (Resumo, Ambiente, URLs, Parametros)
│   ├── keywords/
│   │   ├── api/
│   │   │   ├── test_template/
│   │   │   │   └── kws_objetos_api.resource            # Keywords de API REST para Test Template, CRUD e DataDriver
│   │   │   └── test_template_customized/
│   │   │       └── kws_objetos_api_custom.resource     # Keywords de orquestração customizada (FOR e --prerunmodifier)
│   │   └── web/
│   │       ├── test_template/
│   │       │   └── kws_login.resource                  # Keywords da tela de login + Keyword Template
│   │       └── test_template_customized/
│   │           └── kws_checkout.resource               # Keywords modulares orientadas a dicionários (inputs/outputs)
│   └── pages/
│       ├── login_page.resource                         # Locators da tela de login
│       └── checkout_page.resource                      # Locators de inventário, carrinho e checkout
├── tests/
│   ├── api/
│   │   ├── test_template/
│   │   │   ├── objetos_api_suite.robot                 # Exemplo 7: API com Test Template na suíte + [Template] NONE
│   │   │   ├── objetos_api_inline.robot                # Exemplo 8: API com teste de sucesso (1x) + [Template] inline
│   │   │   ├── objetos_api_template_json.robot         # Exemplo 9: API Data-Driven com Test Template + DataDriver (.json)
│   │   │   └── objetos_api_contrato_negativo.robot     # Exemplo 12: API cenários negativos 404 + JSON Schema
│   │   └── test_template_customized/
│   │       ├── objetos_api_custom_json.robot           # Exemplo 10: API Data-Driven com JSON livre + FOR
│   │       └── objetos_api_prerun_json.robot           # Exemplo 11: API Data-Driven com JSON livre + --prerunmodifier
│   └── web/
│       ├── test_template/
│       │   ├── login_template_suite.robot              # Exemplo 1: Test Template aplicado na suíte inteira
│       │   ├── login_template_inline.robot             # Exemplo 2: [Template] inline misturado com teste normal
│       │   ├── login_template_csv.robot                # Exemplo 3: Test Template lendo .csv com DataDriver
│       │   └── login_template_xlsx.robot               # Exemplo 4: Test Template lendo .xlsx com DataDriver
│       └── test_template_customized/
│           ├── checkout_planilha_for.robot             # Exemplo 5 (2A): Planilha multi-abas com FOR + Python
│           └── checkout_planilha_prerun.robot          # Exemplo 6 (2B): Planilha multi-abas com --prerunmodifier
├── unit_tests/
│   ├── test_json_payload_helper.py                     # Testes unitários (pytest) de payload/tipos/JSON Schema
│   ├── test_planilha_massas.py                         # Testes unitários (pytest) de leitura/escrita multi-abas e FileLock
│   ├── test_prerun_modifiers.py                        # Testes unitários (pytest) dos SuiteVisitors (--prerunmodifier)
│   └── test_gerar_index_pages.py                       # Testes unitários (pytest) do gerador de portal GitHub Pages
├── .editorconfig                                       # Regras de indentação, UTF-8 e quebra de linha LF no editor
├── .gitattributes                                      # Garante normalização LF no Git para arquivos de texto
├── pyproject.toml                                      # Configuração de pytest, Pyrefly e Robocop (lint + format)
├── requirements.txt
└── README.md
```

## Pré-requisitos

- **Python** 3.10+
- **Node.js** 18+ (necessário para o backend Playwright da `robotframework-browser`)

## Instalação

```powershell
# 1. Instalar dependências Python
pip install -r requirements.txt

# 2. Inicializar os binários do Playwright da Browser Library
rfbrowser init chromium
```

## Execução dos Testes

```powershell
# Executar todas as suítes Robot (headless por padrão)
robot -d results tests

# Executar todas as suítes Robot ignorando os moldes das suítes --prerunmodifier
robot -d results -e prerun_molde tests

# Executar vendo o navegador aberto
robot -d results -v HEADLESS:False tests

# Executar apenas um exemplo Web específico
robot -d results tests/web/test_template/login_template_suite.robot
robot -d results tests/web/test_template/login_template_inline.robot
robot -d results tests/web/test_template/login_template_csv.robot
robot -d results tests/web/test_template/login_template_xlsx.robot

# Exemplo 5 (Opção 2A): Planilha multi-abas com FOR + leitura/escrita em Python
robot -d results tests/web/test_template_customized/checkout_planilha_for.robot

# Exemplo 6 (Opção 2B): Planilha multi-abas gerando 1 Test Case por massa via --prerunmodifier
robot --prerunmodifier libs/gerador_massas.py:resources/data/arq_xlsx/massa_checkout_saucedemo.xlsx -d results tests/web/test_template_customized/checkout_planilha_prerun.robot

# Exemplos 7 a 12: Testes de API REST Data-Driven com JSON tipado e JSON Schema
robot -d results tests/api/test_template/objetos_api_suite.robot
robot -d results tests/api/test_template/objetos_api_inline.robot
robot -d results tests/api/test_template/objetos_api_template_json.robot
robot -d results tests/api/test_template/objetos_api_contrato_negativo.robot
robot -d results tests/api/test_template_customized/objetos_api_custom_json.robot
robot --prerunmodifier libs/gerador_cenarios_api.py:resources/data/arq_json/cenarios_objetos_custom.json -d results tests/api/test_template_customized/objetos_api_prerun_json.robot

# Atalhos com Argument Files (-A) — evita digitar comandos longos (compatível com robot e pabot)
robot -A args/all.args tests
robot -A args/prerun_web.args tests/web/test_template_customized/checkout_planilha_prerun.robot
robot -A args/prerun_api.args tests/api/test_template_customized/objetos_api_prerun_json.robot

# Execução paralela com Pabot (múltiplos processos + FileLock no .xlsx)
python -m pabot.pabot --processes 4 -A args/all.args tests
python -m pabot.pabot --testlevelsplit --processes 3 -A args/prerun_web.args tests/web/test_template_customized/checkout_planilha_prerun.robot
python -m pabot.pabot --testlevelsplit --processes 3 -A args/prerun_api.args tests/api/test_template_customized/objetos_api_prerun_json.robot

# Testes unitários (pytest) dos helpers Python (offline, sem browser/rede)
python -m pytest -v

# Linter e formatador oficial do Robot Framework (Robocop 9+)
python -m robocop check resources tests
python -m robocop format resources tests

# Gerar localmente o portal index.html de evidências (mesmo usado no GitHub Pages)
python libs/gerar_index_pages.py results
```

## Esteira CI e Portal de Evidências (GitHub Actions + GitHub Pages)

O workflow [.github/workflows/ci.yml](.github/workflows/ci.yml) é disparado **manualmente** (`workflow_dispatch`, na aba **Actions** do GitHub) e por **agendamento** (`schedule`, de segunda a sexta às 06:00 BRT):

1. **`quality-and-unit`:** valida estilo com `robocop check` e executa os testes unitários `pytest` (Python 3.12).
2. **`api-tests`:** roda as suítes de API em paralelo com `pabot` e publica o artefato `api-results`.
3. **`web-tests`:** inicializa o Chromium, roda as suítes Web E2E em paralelo com `pabot` (com escrita segura via `FileLock` no `.xlsx`) e publica o artefato `web-results` contendo `report.html`, `log.html`, screenshots e as planilhas de resultado preenchidas.
4. **`publish-pages`:** consolida todas as evidências de API e Web, executa `libs/gerar_index_pages.py` para gerar o dashboard `index.html` (com cards de métricas, links para todos os `report.html`/`log.html`, download das planilhas `.xlsx` formatadas e galeria para screenshots `.png` salvos em disco — além dos prints embutidos diretamente no `log.html`) e publica automaticamente no **GitHub Pages** em [sthefanyricardo.github.io/robot-test-template](https://sthefanyricardo.github.io/robot-test-template/) (mesmo quando algum teste falhar, facilitando a análise das falhas).

> Todas as GitHub Actions oficiais do workflow estão atualizadas para versões nativas em **Node.js 24** (`checkout@v7`, `setup-python@v7`, `setup-node@v7`, `upload-artifact@v7`, `download-artifact@v8`, `configure-pages@v6`, `upload-pages-artifact@v5` e `deploy-pages@v5`).

Os relatórios (`report.html` e `log.html`) serão gerados na pasta `results/`.
