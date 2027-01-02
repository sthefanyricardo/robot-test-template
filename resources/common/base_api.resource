*** Settings ***
Documentation    Configurações globais da sessão HTTP e helpers de API REST.

Library          RequestsLibrary
Library          ${EXECDIR}/libs/json_payload_helper.py
Resource         ${EXECDIR}/resources/common/libraries.resource
Resource         ${EXECDIR}/resources/common/paths.resource


*** Variables ***
${API_BASE_URL}         https://jsonplaceholder.typicode.com
${API_SESSION_ALIAS}    jsonplaceholder_api
${API_TIMEOUT}          10


*** Keywords ***
Iniciar Sessao API Objetos
    [Documentation]    Cria a sessão HTTP reutilizável para os testes da API REST.
    Create Session    ${API_SESSION_ALIAS}    ${API_BASE_URL}    verify=${True}    timeout=${API_TIMEOUT}

Encerrar Sessao API Objetos
    [Documentation]    Encerra as sessões HTTP abertas pela suíte.
    Delete All Sessions
