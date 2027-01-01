# robot-template-saucedemo

Projeto de automação de testes em **Robot Framework** com **Browser Library (Playwright)** contra o site [SauceDemo](https://www.saucedemo.com/), demonstrando na prática abordagens de **Test Template / DataDriver** (`test_template/`) e modelos customizados com **planilha multi-abas em Python puro** (`test_template_customized/`).

## Estrutura do Projeto

```text
robot-template-saucedemo/
├── resources/
│   ├── base.resource                       # Configuração do navegador e hooks (Setup/Teardown)
│   ├── data/
│   │   ├── login_invalido.csv              # Massa externa em CSV (DataDriver)
│   │   ├── login_invalido.xlsx             # Massa externa em Excel (DataDriver)
│   │   └── massa_checkout_saucedemo.xlsx   # Planilha multi-abas (Resumo, Ambiente, URLs, Parametros)
│   ├── keywords/
│   │   ├── test_template/
│   │   │   └── kws_login.resource          # Keywords da tela de login + Keyword Template
│   │   └── test_template_customized/
│   │       └── kws_checkout.resource       # Keywords modulares orientadas a dicionários (inputs/outputs)
│   ├── libs/
│   │   ├── planilha_massas.py              # Biblioteca Python pura de leitura/escrita multi-abas
│   │   └── gerador_massas.py               # Pre-run modifier (SuiteVisitor) para gerar testes por massa
│   └── pages/
│       ├── login_page.resource             # Locators da tela de login
│       └── checkout_page.resource          # Locators de inventário, carrinho e checkout
├── tests/
│   ├── test_template/
│   │   ├── login_template_suite.robot      # Exemplo 1: Test Template aplicado na suíte inteira
│   │   ├── login_template_inline.robot     # Exemplo 2: [Template] inline misturado com teste normal
│   │   ├── login_template_csv.robot        # Exemplo 3: Test Template lendo .csv com DataDriver
│   │   └── login_template_xlsx.robot       # Exemplo 4: Test Template lendo .xlsx com DataDriver
│   └── test_template_customized/
│       ├── checkout_planilha_for.robot     # Exemplo 5 (2A): Planilha multi-abas com FOR + Python
│       └── checkout_planilha_prerun.robot  # Exemplo 6 (2B): Planilha multi-abas com --prerunmodifier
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
# Executar todas as suítes (headless por padrão)
robot -d results tests

# Executar vendo o navegador aberto
robot -d results -v HEADLESS:False tests

# Executar apenas um exemplo específico
robot -d results tests/test_template/login_template_suite.robot
robot -d results tests/test_template/login_template_inline.robot
robot -d results tests/test_template/login_template_csv.robot
robot -d results tests/test_template/login_template_xlsx.robot

# Exemplo 5 (Opção 2A): Planilha multi-abas com FOR + leitura/escrita em Python
robot -d results tests/test_template_customized/checkout_planilha_for.robot

# Exemplo 6 (Opção 2B): Planilha multi-abas gerando 1 Test Case por massa via --prerunmodifier
robot --prerunmodifier resources/libs/gerador_massas.py:resources/data/massa_checkout_saucedemo.xlsx -d results tests/test_template_customized/checkout_planilha_prerun.robot
```

Os relatórios (`report.html` e `log.html`) serão gerados na pasta `results/`.
