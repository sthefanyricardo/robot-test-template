*** Settings ***
Documentation    Configurações globais da sessão HTTP e helpers de API REST.

Library    RequestsLibrary
Library    ${EXECDIR}/resources/libs/json_payload_helper.py

Resource    ${EXECDIR}/resources/common/libraries.resource
Resource    ${EXECDIR}/resources/common/paths.resource


*** Variables ***
${API_BASE_URL}        https://jsonplaceholder.typicode.com
${API_SESSION_ALIAS}   jsonplaceholder_api


*** Keywords ***
Iniciar Sessao API Objetos
    [Documentation]    Cria a sessão HTTP reutilizável para os testes da API REST.
    Create Session    ${API_SESSION_ALIAS}    ${API_BASE_URL}    verify=${True}

Encerrar Sessao API Objetos
    [Documentation]    Encerra as sessões HTTP abertas pela suíte.
    Delete All Sessions

Enviar Criacao De Objeto
    [Documentation]    Envia o dicionário Python como JSON tipado via POST /posts e valida o status HTTP.
    [Arguments]    ${payload}    ${expected_status}=201
    ${status_esperado}=    Convert To String    ${expected_status}
    ${response}=    POST On Session
    ...    ${API_SESSION_ALIAS}
    ...    /posts
    ...    json=${payload}
    ...    expected_status=${status_esperado}
    RETURN    ${response}
