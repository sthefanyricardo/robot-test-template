*** Settings ***
Documentation    Keywords modulares do fluxo de Checkout orientadas a dicionários multi-abas (SRP + DRY).
Resource    ${EXECDIR}/resources/common/base_web.resource
Resource    ${EXECDIR}/resources/keywords/web/test_template/kws_login.resource
Resource    ${EXECDIR}/resources/pages/checkout_page.resource


*** Variables ***
${PLANILHA_TRABALHO}    ${EMPTY}
&{AMBIENTE}             &{EMPTY}
&{URLS}                 &{EMPTY}
${INICIO_MASSA}         ${EMPTY}
${ID_MASSA_ATUAL}       ${EMPTY}


*** Keywords ***
# --- Configuração da planilha e ciclo de vida da sessão ---
Carregar Configuracoes Da Planilha
    [Documentation]    Cria a cópia de trabalho da planilha e carrega as abas fixas (Ambiente e URLs) em dicionários.
    [Arguments]    ${planilha_origem}    ${planilha_destino}
    ${planilha_trabalho}=    Preparar Copia Planilha     ${planilha_origem}      ${planilha_destino}
    ${ambiente}=             Carregar Aba Chave Valor    ${planilha_trabalho}    Ambiente
    ${urls}=                 Carregar Aba Chave Valor    ${planilha_trabalho}    URLs
    Set Suite Variable       ${PLANILHA_TRABALHO}        ${planilha_trabalho}
    Set Suite Variable       ${AMBIENTE}                 ${ambiente}
    Set Suite Variable       ${URLS}                     ${urls}

Inicializar Planilha E Configuracoes
    [Documentation]    Carrega configurações da planilha e reutiliza Abrir Navegador de base_web.resource.
    [Arguments]    ${planilha_origem}    ${planilha_destino}
    Carregar Configuracoes Da Planilha    ${planilha_origem}    ${planilha_destino}
    Abrir Navegador    browser=${AMBIENTE}[browser]    headless=${AMBIENTE}[headless]

Iniciar Sessao Da Planilha
    [Documentation]    Reutiliza Iniciar Sessao de base_web.resource passando a URL lida do dicionário ${URLS}.
    [Arguments]    ${url}=${URLS}[base_url]
    Iniciar Sessao    url=${url}

# --- Ações atômicas de negócio (1 responsabilidade por keyword) ---
Autenticar Usuario Da Massa
    [Documentation]    Reutiliza Realizar Login de kws_login.resource e confirma entrada no inventário.
    [Arguments]    ${username}    ${password}
    Realizar Login    ${username}    ${password}
    Get Text    ${TITLE_PRODUCTS}    ==    Products

Ordenar Produtos Se Informado
    [Documentation]    Aplica a ordenação do inventário somente quando informada na massa.
    [Arguments]    ${ordenacao}
    IF    '${ordenacao}' != ''
        Select Options By    ${SELECT_ORDENACAO}    value    ${ordenacao}
    END

Adicionar Produto Ao Carrinho
    [Documentation]    Resolve o locator dinâmico do Page Object checkout_page.resource e adiciona o item.
    [Arguments]    ${nome_produto}
    ${locator_botao}=    Replace String    ${BTN_ADICIONAR_PRODUTO_TEMPLATE}    {produto}    ${nome_produto}
    Click    ${locator_botao}

Adicionar Produtos Da Massa Ao Carrinho
    [Documentation]    Adiciona produto_1 e, se informado, produto_2; retorna a quantidade exibida no carrinho.
    [Arguments]    ${inputs}
    Adicionar Produto Ao Carrinho    ${inputs}[produto_1]
    IF    '${inputs}[produto_2]' != ''
        Adicionar Produto Ao Carrinho    ${inputs}[produto_2]
    END
    ${qtd_itens}=    Get Text    ${BADGE_CARRINHO}
    RETURN    ${qtd_itens}

Ir Para Checkout E Preencher Formulario
    [Documentation]    Navega do inventário até o checkout e submete os dados do comprador.
    [Arguments]    ${primeiro_nome}    ${sobrenome}    ${cep}
    Click        ${LINK_CARRINHO}
    Click        ${BTN_CHECKOUT}
    Fill Text    ${INPUT_FIRST_NAME}     ${primeiro_nome}
    Fill Text    ${INPUT_LAST_NAME}      ${sobrenome}
    Fill Text    ${INPUT_POSTAL_CODE}    ${cep}
    Click        ${BTN_CONTINUE}

Coletar Valores Do Resumo De Compra
    [Documentation]    Lê subtotal, taxa e total da tela de resumo do pedido.
    ${subtotal}=    Get Text    ${LABEL_SUBTOTAL}
    ${taxa}=        Get Text    ${LABEL_TAX}
    ${total}=       Get Text    ${LABEL_TOTAL}
    RETURN    ${subtotal}    ${taxa}    ${total}

Finalizar Compra E Coletar Outputs
    [Documentation]    Finaliza o pedido, valida confirmação, gera evidência e retorna dicionário dinâmico de outputs.
    [Arguments]    ${inputs}    ${qtd_itens}
    ${subtotal}    ${taxa}    ${total}=    Coletar Valores Do Resumo De Compra
    Click          ${BTN_FINISH}
    ${confirmacao}=    Get Text    ${HEADER_COMPLETE}    ==    ${inputs}[resultado_esperado]
    Take Screenshot    filename=evidencia_${inputs}[id_massa]_sucesso_{index}

    &{outputs}=    Create Dictionary
    ...    out_qtd_itens=${qtd_itens}
    ...    out_produto_1=${inputs}[produto_1]
    ...    out_subtotal=${subtotal}
    ...    out_taxa=${taxa}
    ...    out_total=${total}
    ...    out_confirmacao=${confirmacao}

    IF    '${inputs}[produto_2]' != ''
        ${url_final}=    Get Url
        Set To Dictionary    ${outputs}
        ...    out_produto_2=${inputs}[produto_2]
        ...    out_ordenacao=${inputs}[ordenacao]
        ...    out_url_final=${url_final}
    END
    RETURN    ${outputs}

Validar Erro De Checkout E Coletar Outputs
    [Documentation]    Valida o erro de checkout esperado, gera evidência e retorna dicionário de outputs de erro.
    [Arguments]    ${inputs}    ${qtd_itens}
    ${erro_exibido}=    Get Text    ${MSG_CHECKOUT_ERROR}    contains    ${inputs}[resultado_esperado]
    ${url_final}=       Get Url
    Take Screenshot     filename=evidencia_${inputs}[id_massa]_erro_{index}

    &{outputs}=    Create Dictionary
    ...    out_qtd_itens=${qtd_itens}
    ...    out_erro_checkout=${erro_exibido}
    ...    out_url_final=${url_final}
    RETURN    ${outputs}

# --- Orquestrador de alto nível ---
Executar Fluxo De Massa Checkout
    [Documentation]    Orquestra o fluxo completo de checkout a partir do dicionário de inputs
    ...                e retorna o dicionário dinâmico de outputs coletados na tela.
    [Arguments]    ${inputs}
    Autenticar Usuario Da Massa    ${inputs}[username]    ${inputs}[password]
    Ordenar Produtos Se Informado    ${inputs}[ordenacao]
    ${qtd_itens}=    Adicionar Produtos Da Massa Ao Carrinho    ${inputs}
    Ir Para Checkout E Preencher Formulario    ${inputs}[primeiro_nome]    ${inputs}[sobrenome]    ${inputs}[cep]

    IF    '${inputs}[tipo_cenario]' == 'checkout_sucesso'
        ${outputs}=    Finalizar Compra E Coletar Outputs    ${inputs}    ${qtd_itens}
    ELSE
        ${outputs}=    Validar Erro De Checkout E Coletar Outputs    ${inputs}    ${qtd_itens}
    END
    RETURN    ${outputs}

# --- Orquestração multi-massas e auditoria na planilha (FOR e --prerunmodifier) ---
Executar E Gravar Outputs Da Massa
    [Documentation]    Lê os inputs da massa, executa o fluxo de checkout e grava os outputs dinâmicos na planilha.
    [Arguments]    ${id_massa}
    ${inputs}=     Ler Inputs Da Massa               ${PLANILHA_TRABALHO}    ${id_massa}
    ${outputs}=    Executar Fluxo De Massa Checkout  ${inputs}
    Gravar Outputs Da Massa                          ${PLANILHA_TRABALHO}    ${id_massa}    ${outputs}

Processar Uma Massa Com Auditoria
    [Documentation]    Executa uma massa com sessão isolada e registra resultado, data e tempo na aba Resumo (usado no FOR).
    [Arguments]    ${id_massa}
    ${inicio}=    Get Current Date
    ${status}=    Set Variable    PASS
    ${erro}=      Set Variable    ${EMPTY}

    Iniciar Sessao Da Planilha
    TRY
        Executar E Gravar Outputs Da Massa    ${id_massa}
    EXCEPT    AS    ${msg_erro}
        ${status}=    Set Variable    FAIL
        ${erro}=      Set Variable    ${msg_erro}
        Run Keyword And Continue On Failure    Fail    Massa ${id_massa} falhou: ${msg_erro}
    FINALLY
        ${fim}=       Get Current Date
        ${tempo}=     Subtract Date From Date    ${fim}    ${inicio}    result_format=number
        Gravar Resumo Execucao    ${PLANILHA_TRABALHO}    ${id_massa}    ${status}    ${inicio}    ${tempo}    ${erro}
        Encerrar Sessao
    END

Executar Todas As Massas Habilitadas Da Planilha
    [Documentation]    Percorre todas as linhas com executar=SIM na aba Resumo e processa cada massa com auditoria.
    @{massas}=    Listar Massas Para Executar    ${PLANILHA_TRABALHO}
    FOR    ${massa}    IN    @{massas}
        Processar Uma Massa Com Auditoria    ${massa}[id_massa]
    END

Iniciar Execucao Da Massa
    [Documentation]    Test Setup para suíte --prerunmodifier: inicia cronômetro e abre contexto isolado.
    ${inicio}=    Get Current Date
    Set Test Variable    ${INICIO_MASSA}    ${inicio}
    Iniciar Sessao Da Planilha

Executar Cenario De Massa
    [Documentation]    Keyword chamada por cada Test Case gerado pelo --prerunmodifier.
    [Arguments]    ${id_massa}
    Set Test Variable    ${ID_MASSA_ATUAL}    ${id_massa}
    Executar E Gravar Outputs Da Massa    ${id_massa}

Finalizar Execucao Da Massa
    [Documentation]    Test Teardown para suíte --prerunmodifier: grava resultado, data e tempo na aba Resumo e fecha contexto.
    ${fim}=       Get Current Date
    ${tempo}=     Subtract Date From Date    ${fim}    ${INICIO_MASSA}    result_format=number
    Gravar Resumo Execucao
    ...    ${PLANILHA_TRABALHO}
    ...    ${ID_MASSA_ATUAL}
    ...    ${TEST STATUS}
    ...    ${INICIO_MASSA}
    ...    ${tempo}
    ...    ${TEST MESSAGE}
    Encerrar Sessao
