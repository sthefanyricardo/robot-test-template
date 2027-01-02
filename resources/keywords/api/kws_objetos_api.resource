*** Settings ***
Documentation    Keywords modulares de teste de API REST (JSONPlaceholder) usando JSON tipado
...              (Payload Base + Overrides + Remoção de Campos) sem Format String / Replace String.
Resource         ../../base_api.resource


*** Variables ***
${PAYLOAD_BASE_JSON}   ${CURDIR}${/}..${/}..${/}data${/}api${/}objeto_base.json


*** Keywords ***
Consultar Objeto Na API
    [Documentation]    Consulta um registro existente pelo ID via GET /posts/{id} e valida o status HTTP.
    [Arguments]    ${object_id}    ${expected_status}=200
    ${status_esperado}=    Convert To String    ${expected_status}
    ${response}=    GET On Session
    ...    ${API_SESSION_ALIAS}
    ...    /posts/${object_id}
    ...    expected_status=${status_esperado}
    RETURN    ${response}

Atualizar Objeto Na API
    [Documentation]    Atualiza um registro via PUT /posts/{id} enviando JSON tipado e valida o status HTTP.
    [Arguments]    ${object_id}    ${payload}    ${expected_status}=200
    ${status_esperado}=    Convert To String    ${expected_status}
    ${response}=    PUT On Session
    ...    ${API_SESSION_ALIAS}
    ...    /posts/${object_id}
    ...    json=${payload}
    ...    expected_status=${status_esperado}
    RETURN    ${response}

Remover Objeto Criado Na API
    [Documentation]    Remove o registro via DELETE /posts/{id} após a validação do cenário.
    [Arguments]    ${object_id}
    DELETE On Session    ${API_SESSION_ALIAS}    /posts/${object_id}    expected_status=200

Criar E Validar Objeto Com Payload Dinamico
    [Documentation]    Fluxo único reutilizável: monta o JSON tipado a partir do base + overrides + remoções,
    ...                executa o POST, valida valores e tipos exatos retornados e limpa o registro criado.
    [Arguments]    ${overrides}    ${remove_fields}    ${expected_status}=201
    ${payload}=     Montar Payload Json    ${PAYLOAD_BASE_JSON}    ${overrides}    ${remove_fields}
    ${response}=    Enviar Criacao De Objeto    ${payload}    ${expected_status}
    ${body}=        Set Variable    ${response.json()}

    Should Be True    ${body}[id] > 0
    Validar Campos E Tipos Json    ${body}    ${overrides}    ${remove_fields}
    Remover Objeto Criado Na API    ${body}[id]
    RETURN    ${body}
