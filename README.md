# robot-template-saucedemo

Projeto de automação de testes em **Robot Framework** com **Browser Library (Playwright)** demonstrando na prática as três principais abordagens de **Test Template (Data-Driven Testing)** contra o site [SauceDemo](https://www.saucedemo.com/).

## Estrutura do Projeto

```text
robot-template-saucedemo/
├── resources/
│   ├── base.resource                # Configuração do navegador e hooks (Setup/Teardown)
│   ├── data/
│   │   ├── login_invalido.csv       # Massa de dados externa em CSV para DataDriver
│   │   └── login_invalido.xlsx      # Massa de dados externa em Excel (.xlsx) para DataDriver
│   ├── keywords/
│   │   └── kws_login.resource       # Keywords da tela de login + Keyword Template
│   └── pages/
│       └── login_page.resource      # Locators da tela de login
├── tests/
│   ├── login_template_suite.robot   # Exemplo 1: Test Template aplicado na suíte inteira
│   ├── login_template_inline.robot  # Exemplo 2: [Template] inline misturado com teste normal
│   ├── login_template_csv.robot     # Exemplo 3: Test Template lendo arquivo .csv com DataDriver
│   └── login_template_xlsx.robot    # Exemplo 4: Test Template lendo arquivo .xlsx com DataDriver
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
robot -d results tests/login_template_suite.robot
robot -d results tests/login_template_inline.robot
robot -d results tests/login_template_csv.robot
robot -d results tests/login_template_xlsx.robot
```

Os relatórios (`report.html` e `log.html`) serão gerados na pasta `results/`.
