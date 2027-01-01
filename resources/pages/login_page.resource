*** Settings ***
Documentation       Page Object da tela de login do SauceDemo, incluindo a keyword Template.
Resource            ../base.resource


*** Variables ***
${INPUT_USERNAME}       id=user-name
${INPUT_PASSWORD}       id=password
${BTN_LOGIN}            id=login-button
${MSG_ERROR}            css=[data-test="error"]
${TITLE_PRODUCTS}       css=.title


*** Keywords ***
Realizar Login
    [Arguments]    ${username}    ${password}
    Fill Text    ${INPUT_USERNAME}    ${username}
    Fill Text    ${INPUT_PASSWORD}    ${password}
    Click    ${BTN_LOGIN}

Validar Login Com Sucesso
    Get Text    ${TITLE_PRODUCTS}    ==    Products

Validar Tentativa De Login Com Erro
    [Documentation]    Keyword usada como Template para cenários negativos de login.
    [Arguments]    ${username}    ${password}    ${mensagem_esperada}
    Go To    ${BASE_URL}
    Realizar Login    ${username}    ${password}
    Get Text    ${MSG_ERROR}    contains    ${mensagem_esperada}

