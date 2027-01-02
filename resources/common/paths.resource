*** Settings ***
Documentation    Mapeamento centralizado de caminhos de massas (CSV, XLSX, JSON) e arquivos de saída.


*** Variables ***
${DIR_DATA}                             ${CURDIR}${/}..${/}data
${DIR_RESULTS}                          ${CURDIR}${/}..${/}..${/}results

# --- Arquivos CSV ---
${DATA_WEB_LOGIN_CSV}                   ${DIR_DATA}${/}arq_csv${/}login_invalido.csv

# --- Arquivos XLSX ---
${DATA_WEB_LOGIN_XLSX}                  ${DIR_DATA}${/}arq_xlsx${/}login_invalido.xlsx
${DATA_WEB_CHECKOUT_XLSX}               ${DIR_DATA}${/}arq_xlsx${/}massa_checkout_saucedemo.xlsx
${RESULT_WEB_CHECKOUT_FOR_XLSX}         ${DIR_RESULTS}${/}massa_checkout_resultado_for.xlsx
${RESULT_WEB_CHECKOUT_PRERUN_XLSX}      ${DIR_RESULTS}${/}massa_checkout_resultado_prerun.xlsx

# --- Arquivos JSON ---
${DATA_API_OBJETO_BASE_JSON}            ${DIR_DATA}${/}arq_json${/}objeto_base.json
${DATA_API_CRUD_JSON}                   ${DIR_DATA}${/}arq_json${/}crud_objetos.json
${DATA_API_CENARIOS_DATADRIVER_JSON}    ${DIR_DATA}${/}arq_json${/}cenarios_objetos_datadriver.json
${DATA_API_CENARIOS_CUSTOM_JSON}        ${DIR_DATA}${/}arq_json${/}cenarios_objetos_custom.json
