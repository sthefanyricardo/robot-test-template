*** Settings ***
Documentation    Exemplo 1: Validações negativas de login usando Test Template no nível da suíte.
...    Cada linha em *** Test Cases *** gera um caso de teste independente no relatório.
Resource    ${EXECDIR}/resources/keywords/web/test_template/kws_login.resource

Suite Setup       Abrir Navegador
Suite Teardown    Fechar Navegador
Test Setup        Iniciar Sessao
Test Teardown     Encerrar Sessao
Test Template     Validar Tentativa De Login Com Erro


*** Test Cases ***                       USERNAME           PASSWORD        MENSAGEM_ESPERADA
Login com usuário bloqueado              locked_out_user    secret_sauce    Sorry, this user has been locked out.
Login com senha incorreta                standard_user      senha_errada    Username and password do not match
Login com usuário inexistente            nao_existe         secret_sauce    Username and password do not match
Login com usuário em branco              ${EMPTY}           secret_sauce    Username is required
Login com senha em branco                standard_user      ${EMPTY}        Password is required
Login com ambos os campos em branco      ${EMPTY}           ${EMPTY}        Username is required

Deve realizar login com credenciais válidas
    [Tags]    smoke    positivo
    [Template]    NONE
    Realizar Login    standard_user    secret_sauce
    Validar Login Com Sucesso
