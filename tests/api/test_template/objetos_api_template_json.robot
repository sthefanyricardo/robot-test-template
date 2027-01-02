*** Settings ***
Documentation    Exemplo 9 (API - Test Template + DataDriver lendo .json):
...              Lê cenários diretamente de um arquivo .json preservando tipos nativos
...              (str, int, float, bool, list, dict aninhado e null) e aplica overrides dinâmicos
...              sobre um payload base, sem usar Format String ou Replace String.
Resource         ../../../resources/keywords/api/test_template/kws_objetos_api.resource
Library          DataDriver    file=../../../resources/data/arq_json/cenarios_objetos_datadriver.json

Suite Setup      Iniciar Sessao API Objetos
Suite Teardown   Encerrar Sessao API Objetos
Test Template    Executar Cenario API Pelo JSON


*** Test Cases ***
Criar objeto via JSON DataDriver    Default    Default    201


*** Keywords ***
Executar Cenario API Pelo JSON
    [Documentation]    Keyword local exigida pelo DataDriver para mapear as chaves de "arguments" no .json.
    [Arguments]    ${overrides}    ${remove_fields}    ${expected_status}
    Criar E Validar Objeto Com Payload Dinamico    ${overrides}    ${remove_fields}    ${expected_status}
