*** Settings ***
Documentation    Exemplo 8 (API - Teste convencional de sucesso 1x + [Template] inline na mesma suíte):
...              O 1º teste executa um fluxo completo CRUD apenas uma vez via crud_objetos.json.
...              O 2º teste usa [Template] inline para validar várias combinações tipadas no mesmo caso de teste.
Resource         ${EXECDIR}/resources/keywords/api/test_template/kws_objetos_api.resource

Suite Setup      Iniciar Sessao API Objetos
Suite Teardown   Encerrar Sessao API Objetos


*** Test Cases ***
Deve criar consultar atualizar e remover um objeto completo na API com sucesso
    [Documentation]    Teste convencional executado somente uma vez (sem template).
    [Tags]    api    smoke    positivo
    Executar Ciclo CRUD Completo Por Cenario    workstation_crud

Deve criar objetos variando tipos de dados e remocoes via template inline
    [Documentation]    Todas as linhas abaixo são executadas mesmo que uma falhe.
    [Tags]        api    regressao    inline
    [Template]    Criar E Validar Objeto Com Payload Dinamico
    {"name": "Mouse Gamer", "data.price": 249.90, "data.inStock": true, "data.tags": ["gamer"]}    []                      201
    {"name": "Teclado Sem Estoque", "data.price": 350, "data.inStock": false, "data.discount": null}    []                 201
    {"name": "Monitor Sem Tags", "data.price": 1799.0}                                             ["data.tags"]           201
    {"name": "Objeto Minimo", "data": null}                                                        []                      201
