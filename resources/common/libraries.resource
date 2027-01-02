*** Settings ***
Documentation    Bibliotecas padrão e customizadas centralizadas para as camadas Web e API.

Library    Browser
Library    Collections
Library    DateTime
Library    String
Library    RequestsLibrary

# Custom Libraries
Library    ${EXECDIR}/resources/libs/planilha_massas.py
Library    ${EXECDIR}/resources/libs/json_payload_helper.py
Library    ${EXECDIR}/resources/libs/gerador_massas.py
