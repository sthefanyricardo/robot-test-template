*** Settings ***
Documentation    Keywords do fluxo de Checkout orientadas a dicionários multi-abas (sem Test Template / DataDriver).
Library          Collections
Library          DateTime
Library          ../libs/planilha_massas.py
Resource         ../base.resource
Resource         ./kws_login.resource
Resource         ../pages/checkout_page.resource


*** Keywords ***
Inicializar Planilha E Configuracoes
    [Documentation]    Copia a planilha de entrada para results/, carrega as abas fixas (Ambiente e URLs)
    ...                em dicionários de suíte e abre o navegador com as configurações da aba Ambiente.
    [Arguments]    ${planilha_origem}    ${planilha_destino}
    ${planilha_trabalho}=    Preparar Copia Planilha    ${planilha_origem}    ${planilha_destino}
    ${ambiente}=             Carregar Aba Chave Valor    ${planilha_trabalho}    Ambiente
    ${urls}=                 Carregar Aba Chave Valor    ${planilha_trabalho}    URLs
    Set Suite Variable       ${PLANILHA_TRABALHO}    ${planilha_trabalho}
    Set Suite Variable       ${AMBIENTE}             ${ambiente}
    Set Suite Variable       ${URLS}                 ${urls}
    New Browser              browser=${AMBIENTE}[browser]    headless=${AMBIENTE}[headless]

Iniciar Sessao Da Planilha
    [Documentation]    Abre contexto e página isolados usando a base_url lida da aba URLs.
    New Context
    New Page    ${URLS}[base_url]

Adicionar Produto Ao Carrinho
    [Arguments]    ${nome_produto}
    ${btn_adicionar}=    Set Variable
    ...    xpath=//div[@class="inventory_item"][.//div[@data-test="inventory-item-name" and normalize-space()="${nome_produto}"]]//button
    Click    ${btn_adicionar}

Executar Fluxo De Massa Checkout
    [Documentation]    Recebe todos os 11 inputs em um único dicionário e retorna um dicionário
    ...                de outputs de tamanho variável conforme o cenário executado.
    [Arguments]    ${inputs}
    ${id_massa}=    Set Variable    ${inputs}[id_massa]

    # 1. Login usando credenciais da aba Parametros
    Realizar Login    ${inputs}[username]    ${inputs}[password]
    Get Text    ${TITLE_PRODUCTS}    ==    Products

    # 2. Ordenação de produtos e inclusão de 1 ou 2 itens
    IF    '${inputs}[ordenacao]' != ''
        Select Options By    ${SELECT_ORDENACAO}    value    ${inputs}[ordenacao]
    END
    Adicionar Produto Ao Carrinho    ${inputs}[produto_1]
    IF    '${inputs}[produto_2]' != ''
        Adicionar Produto Ao Carrinho    ${inputs}[produto_2]
    END
    ${qtd_itens}=    Get Text    ${BADGE_CARRINHO}

    # 3. Carrinho e preenchimento dos dados de checkout
    Click    ${LINK_CARRINHO}
    Click    ${BTN_CHECKOUT}
    Fill Text    ${INPUT_FIRST_NAME}     ${inputs}[primeiro_nome]
    Fill Text    ${INPUT_LAST_NAME}      ${inputs}[sobrenome]
    Fill Text    ${INPUT_POSTAL_CODE}    ${inputs}[cep]
    Click    ${BTN_CONTINUE}

    # 4. Coleta outputs variáveis conforme o tipo de cenário (sucesso vs erro)
    &{outputs}=    Create Dictionary    out_qtd_itens=${qtd_itens}

    IF    '${inputs}[tipo_cenario]' == 'checkout_sucesso'
        ${subtotal}=    Get Text    ${LABEL_SUBTOTAL}
        ${taxa}=        Get Text    ${LABEL_TAX}
        ${total}=       Get Text    ${LABEL_TOTAL}
        Click           ${BTN_FINISH}
        ${confirmacao}=    Get Text    ${HEADER_COMPLETE}    ==    ${inputs}[resultado_esperado]
        Take Screenshot    filename=evidencia_${id_massa}_sucesso_{index}

        Set To Dictionary    ${outputs}
        ...    out_produto_1=${inputs}[produto_1]
        ...    out_subtotal=${subtotal}
        ...    out_taxa=${taxa}
        ...    out_total=${total}
        ...    out_confirmacao=${confirmacao}

        # Exemplo de outputs extras gerados apenas quando há 2º produto
        IF    '${inputs}[produto_2]' != ''
            ${url_final}=    Get Url
            Set To Dictionary    ${outputs}
            ...    out_produto_2=${inputs}[produto_2]
            ...    out_ordenacao=${inputs}[ordenacao]
            ...    out_url_final=${url_final}
        END
    ELSE
        ${erro_exibido}=    Get Text    ${MSG_CHECKOUT_ERROR}    contains    ${inputs}[resultado_esperado]
        ${url_final}=       Get Url
        Take Screenshot     filename=evidencia_${id_massa}_erro_{index}

        Set To Dictionary    ${outputs}
        ...    out_erro_checkout=${erro_exibido}
        ...    out_url_final=${url_final}
    END

    RETURN    ${outputs}
