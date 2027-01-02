*** Settings ***
Documentation    Exemplo 6 (Opção 2B): Leitura e escrita em planilha multi-abas com --prerunmodifier em Python.
...              Cada linha com executar=SIM na aba Resumo vira 1 Test Case independente no report.html,
...              com Test Teardown gravando automaticamente resultado (${TEST STATUS}), data e tempo.
...
...              Comando para executar:
...              robot --prerunmodifier resources/libs/gerador_massas.py:resources/data/arq_xlsx/massa_checkout_saucedemo.xlsx -d results tests/web/test_template_customized/checkout_planilha_prerun.robot
Resource         ${EXECDIR}/resources/keywords/web/test_template_customized/kws_checkout.resource

Suite Setup      Inicializar Planilha E Configuracoes    ${DATA_WEB_CHECKOUT_XLSX}    ${RESULT_WEB_CHECKOUT_PRERUN_XLSX}
Suite Teardown   Fechar Navegador
Test Setup       Iniciar Execucao Da Massa
Test Teardown    Finalizar Execucao Da Massa


*** Test Cases ***
Molde Gerado Pelo PreRunModifier
    [Tags]        prerun_molde
    [Setup]       NONE
    [Teardown]    NONE
    Skip    Execute esta suíte com: robot --prerunmodifier resources/libs/gerador_massas.py:resources/data/arq_xlsx/massa_checkout_saucedemo.xlsx -d results tests/web/test_template_customized/checkout_planilha_prerun.robot
