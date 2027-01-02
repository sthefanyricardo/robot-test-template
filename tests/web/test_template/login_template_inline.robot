*** Settings ***
Documentation    Exemplo 2: Misturando teste normal e teste com [Template] inline na mesma suíte.
Resource    ${EXECDIR}/resources/keywords/web/test_template/kws_login.resource

Suite Setup       Abrir Navegador
Suite Teardown    Fechar Navegador
Test Setup        Iniciar Sessao
Test Teardown     Encerrar Sessao


*** Test Cases ***
Deve realizar login com credenciais válidas
    [Tags]    smoke    positivo
    Realizar Login    standard_user    secret_sauce
    Validar Login Com Sucesso

Deve exibir erro para combinações inválidas de credenciais
    [Tags]    regressao    negativo
    [Template]    Validar Tentativa De Login Com Erro
    locked_out_user    secret_sauce    Sorry, this user has been locked out.
    standard_user      senha_errada    Username and password do not match
    nao_existe         secret_sauce    Username and password do not match
    ${EMPTY}           secret_sauce    Username is required
    standard_user      ${EMPTY}        Password is required
