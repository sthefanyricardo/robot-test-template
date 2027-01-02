*** Settings ***
Documentation    Exemplo 6 (Opção 2B): Leitura e escrita em planilha multi-abas com --prerunmodifier em Python.
...              Cada linha com executar=SIM na aba Resumo vira 1 Test Case independente no report.html,
...              com Test Teardown gravando automaticamente resultado (${TEST STATUS}), data e tempo.
...
...              Comando para executar:
...              robot --prerunmodifier resources/libs/gerador_massas.py:resources/data/arq_xlsx/massa_checkout_saucedemo.xlsx -d results tests/web/test_template_customized/checkout_planilha_prerun.robot
Resource         ../../../resources/keywords/web/test_template_customized/kws_checkout.resource

Suite Setup      Inicializar Planilha E Configuracoes    ${PLANILHA_ORIGEM}    ${PLANILHA_RESULTADO}
Suite Teardown   Fechar Navegador
Test Setup       Iniciar Execucao Da Massa
Test Teardown    Finalizar Execucao Da Massa


*** Variables ***
${PLANILHA_ORIGEM}       ${CURDIR}${/}..${/}..${/}..${/}resources${/}data${/}arq_xlsx${/}massa_checkout_saucedemo.xlsx
${PLANILHA_RESULTADO}    ${CURDIR}${/}..${/}..${/}..${/}results${/}massa_checkout_resultado_prerun.xlsx
${INICIO_MASSA}          ${EMPTY}
${ID_MASSA_ATUAL}        ${EMPTY}


*** Test Cases ***
Molde Gerado Pelo PreRunModifier
    [Tags]        prerun_molde
    [Setup]       NONE
    [Teardown]    NONE
    Skip    Execute esta suíte com: robot --prerunmodifier resources/libs/gerador_massas.py:resources/data/arq_xlsx/massa_checkout_saucedemo.xlsx -d results tests/web/test_template_customized/checkout_planilha_prerun.robot


*** Keywords ***
Iniciar Execucao Da Massa
    ${inicio}=    Get Current Date
    Set Test Variable    ${INICIO_MASSA}    ${inicio}
    Iniciar Sessao Da Planilha

Executar Cenario De Massa
    [Arguments]    ${id_massa}
    Set Test Variable    ${ID_MASSA_ATUAL}    ${id_massa}
    ${inputs}=     Ler Inputs Da Massa               ${PLANILHA_TRABALHO}    ${id_massa}
    ${outputs}=    Executar Fluxo De Massa Checkout  ${inputs}
    Gravar Outputs Da Massa                          ${PLANILHA_TRABALHO}    ${id_massa}    ${outputs}

Finalizar Execucao Da Massa
    ${fim}=       Get Current Date
    ${tempo}=     Subtract Date From Date    ${fim}    ${INICIO_MASSA}    result_format=number
    Gravar Resumo Execucao
    ...    ${PLANILHA_TRABALHO}
    ...    ${ID_MASSA_ATUAL}
    ...    ${TEST STATUS}
    ...    ${INICIO_MASSA}
    ...    ${tempo}
    ...    ${TEST MESSAGE}
    Encerrar Sessao
