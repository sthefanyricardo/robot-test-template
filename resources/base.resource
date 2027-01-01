*** Settings ***
Documentation       Configurações globais do navegador e hooks de ciclo de vida das suítes e testes.
Library             Browser


*** Variables ***
${BASE_URL}     https://www.saucedemo.com/
${BROWSER}      chromium
${HEADLESS}     True


*** Keywords ***
Abrir Navegador
    [Documentation]    Inicia o navegador uma única vez por suíte.
    New Browser    browser=${BROWSER}    headless=${HEADLESS}

Fechar Navegador
    [Documentation]    Encerra o navegador ao final da suíte.
    Close Browser

Iniciar Sessao
    [Documentation]    Cria contexto e página isolados (cookies e storage limpos) para cada teste.
    New Context
    New Page    ${BASE_URL}

Encerrar Sessao
    [Documentation]    Fecha o contexto ao final do teste garantindo isolamento total entre cenários.
    Close Context
