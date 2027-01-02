*** Settings ***
Documentation     Exemplo 10 (API - JSON livre com FOR, SEM Test Template e SEM DataDriver):
...               Reutiliza as keywords de API lendo uma lista de cenários em .json livre via FOR.

Resource          ${EXECDIR}/resources/keywords/api/test_template_customized/kws_objetos_api_custom.resource

Suite Setup       Iniciar Sessao API Objetos
Suite Teardown    Encerrar Sessao API Objetos


*** Test Cases ***
Executar Cenarios De API Lendo JSON Livre Com FOR
    [Tags]    api    json    for
    Executar Todos Os Cenarios API Do JSON
