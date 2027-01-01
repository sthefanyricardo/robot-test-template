*** Settings ***
Documentation    Keywords modulares do fluxo de Checkout orientadas a dicionários multi-abas (SRP + DRY).
Library          Collections
Library          String
Library          ../libs/planilha_massas.py
Resource         ../base.resource
Resource         ./test_template/kws_login.resource
Resource         ../pages/checkout_page.resource


*** Variables ***
${PLANILHA_TRABALHO}    ${EMPTY}
&{AMBIENTE}             &{EMPTY}
&{URLS}                 &{EMPTY}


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
    [Documentation]    Carrega configurações da planilha e reutiliza Abrir Navegador de base.resource.
    [Arguments]    ${planilha_origem}    ${planilha_destino}
    Carregar Configuracoes Da Planilha    ${planilha_origem}    ${planilha_destino}
    Abrir Navegador    browser=${AMBIENTE}[browser]    headless=${AMBIENTE}[headless]

Iniciar Sessao Da Planilha
    [Documentation]    Reutiliza Iniciar Sessao de base.resource passando a URL lida do dicionário ${URLS}.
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
