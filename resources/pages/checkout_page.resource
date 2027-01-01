*** Settings ***
Documentation    Page Object das telas de inventário, carrinho e checkout do SauceDemo.


*** Variables ***
${SELECT_ORDENACAO}                  css=[data-test="product-sort-container"]
${BTN_ADICIONAR_PRODUTO_TEMPLATE}    xpath=//div[@class="inventory_item"][.//div[@data-test="inventory-item-name" and normalize-space()="{produto}"]]//button
${LINK_CARRINHO}                     css=[data-test="shopping-cart-link"]
${BADGE_CARRINHO}                    css=[data-test="shopping-cart-badge"]
${BTN_CHECKOUT}                      css=[data-test="checkout"]
${INPUT_FIRST_NAME}                  css=[data-test="firstName"]
${INPUT_LAST_NAME}                   css=[data-test="lastName"]
${INPUT_POSTAL_CODE}                 css=[data-test="postalCode"]
${BTN_CONTINUE}                      css=[data-test="continue"]
${BTN_FINISH}                        css=[data-test="finish"]
${LABEL_SUBTOTAL}                    css=[data-test="subtotal-label"]
${LABEL_TAX}                         css=[data-test="tax-label"]
${LABEL_TOTAL}                       css=[data-test="total-label"]
${HEADER_COMPLETE}                   css=[data-test="complete-header"]
${MSG_CHECKOUT_ERROR}                css=[data-test="error"]
