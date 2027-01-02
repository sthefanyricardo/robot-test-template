*** Settings ***
Documentation    Exemplo 4: Test Template alimentado por arquivo Excel (.xlsx) usando DataDriver.
...    Cada linha da aba LoginInvalido em resources/data/arq_xlsx/login_invalido.xlsx gera dinamicamente um caso de teste.

Resource    ../../../resources/keywords/web/test_template/kws_login.resource
Library    DataDriver    file=../../../resources/data/arq_xlsx/login_invalido.xlsx    sheet_name=LoginInvalido

Suite Setup       Abrir Navegador
Suite Teardown    Fechar Navegador
Test Setup        Iniciar Sessao
Test Teardown     Encerrar Sessao
Test Template     Validar Login Invalido Pelo XLSX


*** Test Cases ***
Login inválido via XLSX com ${username}    Default    Default    Default


*** Keywords ***
Validar Login Invalido Pelo XLSX
    [Documentation]    O DataDriver exige que a keyword do Test Template esteja definida no próprio .robot
    ...                para inspecionar os nomes dos [Arguments] e mapeá-los às colunas da planilha .xlsx.
    [Arguments]    ${username}    ${password}    ${mensagem_esperada}
    Validar Tentativa De Login Com Erro    ${username}    ${password}    ${mensagem_esperada}
