*** Settings ***
Documentation    Configurações globais do navegador e hooks de ciclo de vida das suítes e testes.

Library          RequestsLibrary
Library          ./libs/json_payload_helper.py


*** Variables ***
${API_BASE_URL}        https://api.restful-api.dev
${API_SESSION_ALIAS}   restful_api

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
