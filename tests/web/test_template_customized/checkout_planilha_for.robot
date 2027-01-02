*** Settings ***
Documentation    Exemplo 5 (Opção 2A): Leitura e escrita em planilha multi-abas SEM Test Template e SEM DataDriver.
...              Usa biblioteca Python pura + laço FOR + TRY/EXCEPT/FINALLY para gravar outputs variáveis
...              na aba Parametros e auditoria (resultado, data, tempo) na aba Resumo.
Resource         ../../../resources/keywords/web/test_template_customized/kws_checkout.resource

Suite Setup      Inicializar Planilha E Configuracoes    ${PLANILHA_ORIGEM}    ${PLANILHA_RESULTADO}
Suite Teardown   Fechar Navegador


*** Variables ***
${PLANILHA_ORIGEM}       ${CURDIR}${/}..${/}..${/}..${/}resources${/}data${/}arq_xlsx${/}massa_checkout_saucedemo.xlsx
${PLANILHA_RESULTADO}    ${CURDIR}${/}..${/}..${/}..${/}results${/}massa_checkout_resultado_for.xlsx


*** Test Cases ***
Executar Todas As Massas Habilitadas Na Planilha Via FOR
    [Tags]    planilha    for    checkout
    @{massas}=    Listar Massas Para Executar    ${PLANILHA_TRABALHO}
    FOR    ${massa}    IN    @{massas}
        Processar Uma Massa Com Auditoria    ${massa}[id_massa]
    END


*** Keywords ***
Processar Uma Massa Com Auditoria
    [Arguments]    ${id_massa}
    ${inicio}=    Get Current Date
    ${status}=    Set Variable    PASS
    ${erro}=      Set Variable    ${EMPTY}

    Iniciar Sessao Da Planilha
    TRY
        ${inputs}=     Ler Inputs Da Massa               ${PLANILHA_TRABALHO}    ${id_massa}
        ${outputs}=    Executar Fluxo De Massa Checkout  ${inputs}
        Gravar Outputs Da Massa                          ${PLANILHA_TRABALHO}    ${id_massa}    ${outputs}
    EXCEPT    AS    ${msg_erro}
        ${status}=    Set Variable    FAIL
        ${erro}=      Set Variable    ${msg_erro}
        Run Keyword And Continue On Failure    Fail    Massa ${id_massa} falhou: ${msg_erro}
    FINALLY
        ${fim}=       Get Current Date
        ${tempo}=     Subtract Date From Date    ${fim}    ${inicio}    result_format=number
        Gravar Resumo Execucao    ${PLANILHA_TRABALHO}    ${id_massa}    ${status}    ${inicio}    ${tempo}    ${erro}
        Encerrar Sessao
    END
