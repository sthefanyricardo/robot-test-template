*** Settings ***
Documentation     Exemplo 5 (Opção 2A): Leitura e escrita em planilha multi-abas SEM Test Template e SEM DataDriver.
...               Usa biblioteca Python pura + laço FOR + TRY/EXCEPT/FINALLY para gravar outputs variáveis
...               na aba Parametros e auditoria (resultado, data, tempo) na aba Resumo.

Resource          ${EXECDIR}/resources/keywords/web/test_template_customized/kws_checkout.resource

Suite Setup       Inicializar Planilha E Configuracoes    ${DATA_WEB_CHECKOUT_XLSX}    ${RESULT_WEB_CHECKOUT_FOR_XLSX}
Suite Teardown    Fechar Navegador


*** Test Cases ***
Executar Todas As Massas Habilitadas Na Planilha Via FOR
    [Tags]    planilha    for    checkout
    Executar Todas As Massas Habilitadas Da Planilha
