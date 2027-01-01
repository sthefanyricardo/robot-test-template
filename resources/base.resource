*** Settings ***
Documentation       Configurações globais do navegador e hooks de ciclo de vida das suítes.
Library             Browser


*** Variables ***
${BASE_URL}     https://www.saucedemo.com/
${BROWSER}      chromium
${HEADLESS}     True


*** Keywords ***
Abrir Navegador
    New Browser    browser=${BROWSER}    headless=${HEADLESS}
    New Context
    New Page    ${BASE_URL}

Fechar Navegador
    Close Browser
