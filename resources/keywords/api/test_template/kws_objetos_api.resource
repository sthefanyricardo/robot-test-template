*** Settings ***
Documentation    Keywords modulares de teste de API REST (JSONPlaceholder) para abordagens de Test Template e DataDriver.

Resource         ${EXECDIR}/resources/common/base_api.resource


*** Keywords ***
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

Consultar Objeto Na API
    [Documentation]    Consulta um registro existente pelo ID via GET /posts/{id} e valida o status HTTP.
    [Arguments]    ${object_id}    ${expected_status}=200
    ${status_esperado}=    Convert To String    ${expected_status}
    ${response}=    GET On Session
    ...    ${API_SESSION_ALIAS}
    ...    /posts/${object_id}
    ...    expected_status=${status_esperado}
    RETURN    ${response}

Atualizar Objeto Na API
    [Documentation]    Atualiza um registro via PUT /posts/{id} enviando JSON tipado e valida o status HTTP.
    [Arguments]    ${object_id}    ${payload}    ${expected_status}=200
    ${status_esperado}=    Convert To String    ${expected_status}
    ${response}=    PUT On Session
    ...    ${API_SESSION_ALIAS}
    ...    /posts/${object_id}
    ...    json=${payload}
    ...    expected_status=${status_esperado}
    RETURN    ${response}

Remover Objeto Criado Na API
    [Documentation]    Remove o registro via DELETE /posts/{id} após a validação do cenário.
    [Arguments]    ${object_id}
    DELETE On Session    ${API_SESSION_ALIAS}    /posts/${object_id}    expected_status=200

Criar E Validar Objeto Com Payload
    [Documentation]    Monta o payload tipado, envia POST /posts e valida contrato JSON Schema, ID, valores e tipos.
    [Arguments]    ${overrides}    ${remove_fields}=[]    ${expected_status}=201
    ${payload}=    Montar Payload Json    ${DATA_API_OBJETO_BASE_JSON}    ${overrides}    ${remove_fields}
    ${response}=    Enviar Criacao De Objeto    ${payload}    ${expected_status}
    ${body}=    Set Variable    ${response.json()}
    Validar Contrato Json Schema    ${body}    ${SCHEMA_API_OBJETO_CRIADO_JSON}
    Should Be True    ${body}[id] > 0
    Validar Campos E Tipos Json    ${body}    ${overrides}    ${remove_fields}
    RETURN    ${payload}    ${body}

Consultar E Validar Objeto Existente
    [Documentation]    Consulta um registro via GET /posts/{id}, valida contrato JSON Schema e confirma o ID retornado.
    [Arguments]    ${object_id}    ${expected_status}=200
    ${response}=    Consultar Objeto Na API    ${object_id}    ${expected_status}
    ${body}=    Set Variable    ${response.json()}
    Validar Contrato Json Schema    ${body}    ${SCHEMA_API_POST_EXISTENTE_JSON}
    Should Be Equal As Integers    ${body}[id]    ${object_id}
    RETURN    ${body}

Consultar E Validar Objeto Inexistente
    [Documentation]    Consulta um registro inexistente via GET /posts/{id}, valida status 404 e contrato de erro vazio.
    [Arguments]    ${object_id}    ${expected_status}=404
    ${response}=    Consultar Objeto Na API    ${object_id}    ${expected_status}
    ${body}=    Set Variable    ${response.json()}
    Validar Contrato Json Schema    ${body}    ${SCHEMA_API_ERRO_404_JSON}
    Should Be Empty    ${body}
    RETURN    ${body}

Atualizar E Validar Objeto Existente
    [Documentation]    Atualiza um registro via PUT /posts/{id} e valida campos e tipos retornados.
    [Arguments]    ${object_id}    ${payload}    ${overrides}    ${remove_fields}=[]    ${expected_status}=200
    ${response}=    Atualizar Objeto Na API    ${object_id}    ${payload}    ${expected_status}
    Validar Campos E Tipos Json    ${response.json()}    ${overrides}    ${remove_fields}
    RETURN    ${response.json()}

Criar E Validar Objeto Com Payload Dinamico
    [Documentation]    Fluxo único reutilizável para Data-Driven: cria, valida valores/tipos e limpa o registro.
    [Arguments]    ${overrides}    ${remove_fields}    ${expected_status}=201
    ${payload}    ${body}=    Criar E Validar Objeto Com Payload    ${overrides}    ${remove_fields}    ${expected_status}    # robocop: off=VAR02
    Remover Objeto Criado Na API    ${body}[id]
    RETURN    ${body}

Executar Ciclo CRUD Completo De Objeto
    [Documentation]    Encapsula o ciclo completo POST -> GET -> PUT -> DELETE com todas as validações.
    [Arguments]    ${overrides}    ${object_id}=1    ${remove_fields}=[]
    ${payload}    ${body_post}=    Criar E Validar Objeto Com Payload    ${overrides}    ${remove_fields}
    Consultar E Validar Objeto Existente    ${object_id}
    Atualizar E Validar Objeto Existente    ${object_id}    ${payload}    ${overrides}    ${remove_fields}
    Remover Objeto Criado Na API    ${object_id}
    RETURN    ${body_post}

Executar Ciclo CRUD Completo Por Cenario
    [Documentation]    Carrega um cenário nomeado de crud_objetos.json e executa o ciclo CRUD completo.
    [Arguments]    ${nome_cenario}
    ${cenario}=    Carregar Objeto Json    ${DATA_API_CRUD_JSON}    ${nome_cenario}
    ${body_post}=    Executar Ciclo CRUD Completo De Objeto
    ...    ${cenario}[overrides]
    ...    ${cenario}[object_id]
    ...    ${cenario}[remove_fields]
    RETURN    ${body_post}
