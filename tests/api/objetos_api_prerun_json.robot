*** Settings ***
Documentation    Exemplo API (--prerunmodifier em Python lendo JSON livre):
...              Cada cenário com executar=true em resources/data/arq_json/cenarios_objetos_custom.json
...              vira 1 Test Case independente no report.html, sem precisar do formato rígido do DataDriver.
...
...              Comando para executar:
...              robot --prerunmodifier resources/libs/gerador_cenarios_api.py:resources/data/arq_json/cenarios_objetos_custom.json -d results tests/api/objetos_api_prerun_json.robot
Resource         ../../resources/keywords/api/kws_objetos_api.resource

Suite Setup      Iniciar Sessao API Objetos
Suite Teardown   Encerrar Sessao API Objetos


*** Variables ***
${ARQUIVO_CENARIOS_API}    ${CURDIR}${/}..${/}..${/}resources${/}data${/}arq_json${/}cenarios_objetos_custom.json


*** Test Cases ***
Molde Gerado Pelo PreRunModifier API
    [Tags]    api    prerun_molde
    Skip    Execute esta suíte com: robot --prerunmodifier resources/libs/gerador_cenarios_api.py:resources/data/arq_json/cenarios_objetos_custom.json -d results tests/api/objetos_api_prerun_json.robot


*** Keywords ***
Executar Cenario API Por ID
    [Arguments]    ${cenario_id}
    ${cenario}=    Buscar Cenario Json Por Id    ${ARQUIVO_CENARIOS_API}    ${cenario_id}
    Criar E Validar Objeto Com Payload Dinamico
    ...    ${cenario}[overrides]
    ...    ${cenario}[remove_fields]
    ...    ${cenario}[expected_status]
