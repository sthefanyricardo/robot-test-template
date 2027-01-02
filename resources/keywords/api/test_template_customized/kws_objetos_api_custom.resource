*** Settings ***
Documentation    Keywords de orquestração customizada de API REST (JSON livre via FOR e --prerunmodifier).
Resource         ../test_template/kws_objetos_api.resource


*** Variables ***
${ARQUIVO_CENARIOS_API}    ${CURDIR}${/}..${/}..${/}..${/}data${/}arq_json${/}cenarios_objetos_custom.json


*** Keywords ***
Executar Todos Os Cenarios API Do JSON
    [Documentation]    Lê os cenários ativos do arquivo .json livre e executa cada um via FOR sem interromper em falhas.
    [Arguments]    ${caminho_json}=${ARQUIVO_CENARIOS_API}
    @{cenarios}=    Carregar Cenarios Json    ${caminho_json}
    FOR    ${cenario}    IN    @{cenarios}
        Log    Executando cenário ${cenario}[id]: ${cenario}[nome]
        Run Keyword And Continue On Failure
        ...    Criar E Validar Objeto Com Payload Dinamico
        ...    ${cenario}[overrides]
        ...    ${cenario}[remove_fields]
        ...    ${cenario}[expected_status]
    END

Executar Cenario API Por ID
    [Documentation]    Busca um cenário pelo ID no arquivo .json livre (usado pelo --prerunmodifier) e executa o fluxo.
    [Arguments]    ${cenario_id}    ${caminho_json}=${ARQUIVO_CENARIOS_API}
    ${cenario}=    Buscar Cenario Json Por Id    ${caminho_json}    ${cenario_id}
    Criar E Validar Objeto Com Payload Dinamico
    ...    ${cenario}[overrides]
    ...    ${cenario}[remove_fields]
    ...    ${cenario}[expected_status]
