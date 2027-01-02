*** Settings ***
Documentation    Keywords da tela de login do SauceDemo.

Resource         ${EXECDIR}/resources/common/base_web.resource
Resource         ${EXECDIR}/resources/pages/login_page.resource


*** Keywords ***
Realizar Login
    [Arguments]    ${username}    ${password}
    Fill Text    ${INPUT_USERNAME}    ${username}
    Fill Text    ${INPUT_PASSWORD}    ${password}
    Click    ${BTN_LOGIN}

Validar Login Com Sucesso
    Get Text    ${TITLE_PRODUCTS}    ==    Products
    Take Screenshot    filename=evidencia_login_sucesso_{index}

Validar Tentativa De Login Com Erro
    [Documentation]    Keyword usada como Template para cenários negativos de login.
    [Arguments]    ${username}    ${password}    ${mensagem_esperada}
    Realizar Login    ${username}    ${password}
    Get Text    ${MSG_ERROR}    contains    ${mensagem_esperada}
    Take Screenshot    filename=evidencia_login_erro_{index}
    Click    ${BTN_CLOSE_ERROR}
    Wait For Elements State    ${MSG_ERROR}    detached
