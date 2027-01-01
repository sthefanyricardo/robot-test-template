*** Settings ***
Documentation       Exemplo 3: Test Template alimentado por arquivo externo (.csv) usando DataDriver.
...                 Cada linha do arquivo data/login_invalido.csv gera dinamicamente um caso de teste.
Resource            ../resources/pages/login_page.resource
Library             DataDriver    file=../data/login_invalido.csv    encoding=utf-8    dialect=excel

Suite Setup         Abrir Navegador
Suite Teardown      Fechar Navegador
Test Template       Validar Login Invalido Pelo CSV


*** Test Cases ***
Login inválido via CSV com ${username}    Default    Default    Default


*** Keywords ***
Validar Login Invalido Pelo CSV
    [Documentation]    O DataDriver exige que a keyword do Test Template esteja definida no próprio .robot
    ...                para inspecionar os nomes dos [Arguments] e mapeá-los às colunas do CSV.
    [Arguments]    ${username}    ${password}    ${mensagem_esperada}
    Validar Tentativa De Login Com Erro    ${username}    ${password}    ${mensagem_esperada}
