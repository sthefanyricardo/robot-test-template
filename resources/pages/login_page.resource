*** Settings ***
Documentation    Page Object da tela de login do SauceDemo.


*** Variables ***
${INPUT_USERNAME}       id=user-name
${INPUT_PASSWORD}       id=password
${BTN_LOGIN}            id=login-button
${MSG_ERROR}            css=[data-test="error"]
${BTN_CLOSE_ERROR}      css=[data-test="error-button"]
${TITLE_PRODUCTS}       css=.title

