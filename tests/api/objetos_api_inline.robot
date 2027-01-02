*** Settings ***
Documentation    Exemplo API (Teste convencional de sucesso 1x + [Template] inline na mesma suíte):
...              O 1º teste executa um fluxo completo de sucesso apenas uma vez (POST -> GET -> DELETE).
...              O 2º teste usa [Template] inline para validar várias combinações tipadas no mesmo caso de teste.
Resource         ../../resources/keywords/api/kws_objetos_api.resource

Suite Setup      Iniciar Sessao API Objetos
Suite Teardown   Encerrar Sessao API Objetos


*** Test Cases ***
Deve criar consultar atualizar e remover um objeto completo na API com sucesso
    [Documentation]    Teste convencional executado somente uma vez (sem template).
    [Tags]    api    smoke    positivo
    ${overrides}=    Set Variable    {"name": "Workstation Pro", "data.year": 2027, "data.price": 9899.90, "data.inStock": true, "data.tags": ["pro", "workstation"], "data.specs.ramGb": 64}
    ${payload}=      Montar Payload Json    ${PAYLOAD_BASE_JSON}    ${overrides}    []
    ${resp_post}=    Enviar Criacao De Objeto    ${payload}    201
    Validar Campos E Tipos Json    ${resp_post.json()}    ${overrides}    []

    ${resp_get}=     Consultar Objeto Na API    1    200
    Should Be Equal As Integers    ${resp_get.json()}[id]    1

    ${resp_put}=     Atualizar Objeto Na API    1    ${payload}    200
    Validar Campos E Tipos Json    ${resp_put.json()}    ${overrides}    []

    Remover Objeto Criado Na API    1

Deve criar objetos variando tipos de dados e remocoes via template inline
    [Documentation]    Todas as linhas abaixo são executadas mesmo que uma falhe.
    [Tags]        api    regressao    inline
    [Template]    Criar E Validar Objeto Com Payload Dinamico
    {"name": "Mouse Gamer", "data.price": 249.90, "data.inStock": true, "data.tags": ["gamer"]}    []                      201
    {"name": "Teclado Sem Estoque", "data.price": 350, "data.inStock": false, "data.discount": null}    []                 201
    {"name": "Monitor Sem Tags", "data.price": 1799.0}                                             ["data.tags"]           201
    {"name": "Objeto Minimo", "data": null}                                                        []                      201
