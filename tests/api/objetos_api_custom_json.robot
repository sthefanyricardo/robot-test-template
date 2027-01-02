*** Settings ***
Documentation    Exemplo 8 (API + JSON livre com FOR, SEM Test Template e SEM DataDriver):
...              Reutiliza exatamente a mesma keyword Criar E Validar Objeto Com Payload Dinamico
...              lendo uma lista de cenários em .json com estrutura livre.
Resource         ../../resources/keywords/api/kws_objetos_api.resource

Suite Setup      Iniciar Sessao API Objetos
Suite Teardown   Encerrar Sessao API Objetos


*** Variables ***
${ARQUIVO_CENARIOS_API}    ${CURDIR}${/}..${/}..${/}resources${/}data${/}arq_json${/}cenarios_objetos_custom.json


*** Test Cases ***
Executar Cenarios De API Lendo JSON Livre Com FOR
    [Tags]    api    json    for
    @{cenarios}=    Carregar Cenarios Json    ${ARQUIVO_CENARIOS_API}
    FOR    ${cenario}    IN    @{cenarios}
        Log    Executando cenário ${cenario}[id]: ${cenario}[nome]
        Run Keyword And Continue On Failure
        ...    Criar E Validar Objeto Com Payload Dinamico
        ...    ${cenario}[overrides]
        ...    ${cenario}[remove_fields]
        ...    ${cenario}[expected_status]
    END
