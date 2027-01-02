*** Settings ***
Documentation    Configurações globais da sessão HTTP e helpers de API REST.

Library    Browser
Library    Collections
Library    DateTime
Library    String
Library    RequestsLibrary

# Custom Librariies
Library    ./libs/planilha_massas.py
Library    ./libs/gerador_massas.py
Library    ./libs/json_payload_helper.py
