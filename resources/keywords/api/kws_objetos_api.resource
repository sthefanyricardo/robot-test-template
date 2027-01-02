*** Settings ***
Documentation    Keywords modulares de teste de API REST (restful-api.dev) usando JSON tipado
...              (Payload Base + Overrides + Remoção de Campos) sem Format String / Replace String.
Library          RequestsLibrary
Library          ../../libs/json_payload_helper.py


*** Variables ***
${API_BASE_URL}        https://api.restful-api.dev
${API_SESSION_ALIAS}   restful_api
${PAYLOAD_BASE_JSON}   ${CURDIR}${/}..${/}..${/}data${/}api${/}objeto_base.json


*** Keywords ***
Iniciar Sessao API Objetos
    [Documentation]    Cria a sessão HTTP reutilizável para os testes da API de objetos.
    Create Session    ${API_SESSION_ALIAS}    ${API_BASE_URL}    verify=${True}

Encerrar Sessao API Objetos
    [Documentation]    Encerra as sessões HTTP abertas pela suíte.
    Delete All Sessions

Enviar Criacao De Objeto
    [Documentation]    Envia o dicionário Python como JSON tipado via POST /objects e valida o status HTTP.
    [Arguments]    ${payload}    ${expected_status}=200
    ${status_esperado}=    Convert To String    ${expected_status}
    ${response}=    POST On Session
    ...    ${API_SESSION_ALIAS}
    ...    /objects
    ...    json=${payload}
    ...    expected_status=${status_esperado}
    RETURN    ${response}

Remover Objeto Criado Na API
    [Documentation]    Limpa o recurso criado na API pública após a validação do cenário.
    [Arguments]    ${object_id}
    DELETE On Session    ${API_SESSION_ALIAS}    /objects/${object_id}    expected_status=200

Criar E Validar Objeto Com Payload Dinamico
    [Documentation]    Fluxo único reutilizável: monta o JSON tipado a partir do base + overrides + remoções,
    ...                executa o POST, valida valores e tipos exatos retornados e limpa o registro criado.
    [Arguments]    ${overrides}    ${remove_fields}    ${expected_status}=200
    ${payload}=     Montar Payload Json    ${PAYLOAD_BASE_JSON}    ${overrides}    ${remove_fields}
    ${response}=    Enviar Criacao De Objeto    ${payload}    ${expected_status}
    ${body}=        Set Variable    ${response.json()}

    Should Not Be Empty    ${body}[id]
    Validar Campos E Tipos Json    ${body}    ${overrides}    ${remove_fields}
    Remover Objeto Criado Na API    ${body}[id]
    RETURN    ${body}
