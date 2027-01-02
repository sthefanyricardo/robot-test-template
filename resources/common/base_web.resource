*** Settings ***
Documentation    Configurações globais do navegador e hooks de ciclo de vida das suítes e testes.

Library          Browser
Library          ${EXECDIR}/libs/planilha_massas.py
Resource         ${EXECDIR}/resources/common/libraries.resource
Resource         ${EXECDIR}/resources/common/paths.resource


*** Variables ***
${BASE_URL}    https://www.saucedemo.com/
${BROWSER}     chromium
${HEADLESS}    True


*** Keywords ***
Abrir Navegador
    [Documentation]    Inicia o navegador uma única vez por suíte.
    [Arguments]    ${browser}=${BROWSER}    ${headless}=${HEADLESS}
    New Browser    browser=${browser}    headless=${headless}

Fechar Navegador
    [Documentation]    Encerra o navegador ao final da suíte.
    Close Browser

Iniciar Sessao
    [Documentation]    Cria contexto e página isolados (cookies e storage limpos) para cada teste.
    [Arguments]    ${url}=${BASE_URL}
    New Context
    New Page    ${url}

Encerrar Sessao
    [Documentation]    Fecha o contexto ao final do teste garantindo isolamento total entre cenários.
    Close Context
