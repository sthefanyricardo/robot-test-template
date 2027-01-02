*** Settings ***
Documentation    Bibliotecas padrão e customizadas centralizadas para as camadas Web e API.

Library    Browser
Library    Collections
Library    DateTime
Library    String
Library    RequestsLibrary

# Custom Libraries
Library    ../libs/planilha_massas.py
Library    ../libs/json_payload_helper.py
Library    ../libs/gerador_massas.py
