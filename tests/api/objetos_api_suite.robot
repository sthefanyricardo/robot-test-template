*** Settings ***
Documentation    Exemplo API (Test Template na suíte + [Template] NONE):
...              Cada linha em *** Test Cases *** gera 1 caso de teste independente no relatório,
...              variando tipos nativos JSON sem usar Format String/Replace String, e o último
...              cenário usa [Template] NONE para executar um fluxo CRUD convencional passo a passo.
Resource         ../../resources/keywords/api/kws_objetos_api.resource

Suite Setup      Iniciar Sessao API Objetos
Suite Teardown   Encerrar Sessao API Objetos
Test Template    Criar E Validar Objeto Com Payload Dinamico


*** Test Cases ***                                        OVERRIDES                                                                                            REMOVE_FIELDS                         EXPECTED_STATUS
Criar notebook alterando string, float e int              {"name": "Notebook Dev", "data.price": 4599.90, "data.specs.ramGb": 32}                                []                                    201
Criar produto sem estoque com bool false e null           {"name": "Headset Studio", "data.inStock": false, "data.discount": null}                               []                                    201
Criar produto removendo tags e storageGb                  {"name": "Webcam 4K", "data.price": 699}                                                               ["data.tags", "data.specs.storageGb"]    201
Criar produto com nova chave aninhada e lista vazia       {"name": "SSD NVMe 2TB", "data.tags": [], "data.specs.interface": "PCIe 4.0"}                          []                                    201

Deve executar ciclo CRUD completo (POST, GET, PUT e DELETE) com sucesso
    [Documentation]    Usa [Template] NONE para desativar o Test Template global apenas neste cenário.
    [Tags]        api    smoke    positivo    crud
    [Template]    NONE
    Executar Ciclo CRUD Completo De Objeto
    ...    {"name": "Tablet Pro CRUD", "data.price": 3199.50, "data.inStock": true, "data.specs.ramGb": 8}
