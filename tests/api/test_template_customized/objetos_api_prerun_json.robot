*** Settings ***
Documentation    Exemplo 11 (API - --prerunmodifier em Python lendo JSON livre):
...              Cada cenário com executar=true em resources/data/arq_json/cenarios_objetos_custom.json
...              vira 1 Test Case independente no report.html, sem precisar do formato rígido do DataDriver.
...
...              Comando para executar:
...              robot --prerunmodifier resources/libs/gerador_cenarios_api.py:resources/data/arq_json/cenarios_objetos_custom.json -d results tests/api/test_template_customized/objetos_api_prerun_json.robot
Resource         ${EXECDIR}/resources/keywords/api/test_template_customized/kws_objetos_api_custom.resource

Suite Setup      Iniciar Sessao API Objetos
Suite Teardown   Encerrar Sessao API Objetos


*** Test Cases ***
Molde Gerado Pelo PreRunModifier API
    [Tags]    api    prerun_molde
    Skip    Execute esta suíte com: robot --prerunmodifier resources/libs/gerador_cenarios_api.py:resources/data/arq_json/cenarios_objetos_custom.json -d results tests/api/test_template_customized/objetos_api_prerun_json.robot
