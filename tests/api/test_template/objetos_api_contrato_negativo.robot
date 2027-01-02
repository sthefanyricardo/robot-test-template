*** Settings ***
Documentation     Exemplo 12 (API - Cenários Negativos 404 + Validação de Contrato JSON Schema):
...               Valida retornos HTTP 404 e contrato de erro lendo cenários negativos em .json via DataDriver.

Resource          ${EXECDIR}/resources/keywords/api/test_template/kws_objetos_api.resource
Library           DataDriver    file=${DATA_API_CENARIOS_NEGATIVOS_JSON}

Suite Setup       Iniciar Sessao API Objetos
Suite Teardown    Encerrar Sessao API Objetos
Test Template     Validar Consulta Inexistente Na API


*** Test Cases ***
Consultar registro inexistente ${object_id}    999999    404


*** Keywords ***
Validar Consulta Inexistente Na API
    [Documentation]    Keyword ponte do DataDriver para cenários negativos de consulta 404.
    [Arguments]    ${object_id}    ${expected_status}
    Consultar E Validar Objeto Inexistente    ${object_id}    ${expected_status}
