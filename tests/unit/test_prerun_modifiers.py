"""Testes unitários para os Pre-run Modifiers (gerador_massas.py e gerador_cenarios_api.py)."""

from pathlib import Path
import sys

from robot.running import TestSuite as RobotSuite

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "resources" / "libs"))

import gerador_massas
import gerador_cenarios_api


XLSX_CHECKOUT = ROOT_DIR / "resources" / "data" / "arq_xlsx" / "massa_checkout_saucedemo.xlsx"
JSON_CUSTOM = ROOT_DIR / "resources" / "data" / "arq_json" / "cenarios_objetos_custom.json"


def test_gerador_massas_expoe_alias_e_cria_testes_ativos_com_hooks():
    assert gerador_massas.gerador_massas is gerador_massas.GeradorMassas

    suite = RobotSuite(name="CheckoutPrerun")
    suite.tests.create(name="Molde")

    modifier = gerador_massas.GeradorMassas(str(XLSX_CHECKOUT))
    suite.visit(modifier)

    assert len(suite.tests) == 3
    nomes = [t.name for t in suite.tests]
    assert nomes[0].startswith("M01 - ")
    assert nomes[1].startswith("M02 - ")
    assert nomes[2].startswith("M03 - ")
    assert all("M04" not in n for n in nomes)

    primeiro = suite.tests[0]
    assert primeiro.setup.name == "Iniciar Execucao Da Massa"
    assert primeiro.teardown.name == "Finalizar Execucao Da Massa"
    assert primeiro.body[0].name == "Executar Cenario De Massa"
    assert list(primeiro.body[0].args) == ["M01"]
    assert "checkout" in list(primeiro.tags)


def test_gerador_cenarios_api_expoe_alias_e_filtra_cenarios_inativos():
    assert gerador_cenarios_api.gerador_cenarios_api is gerador_cenarios_api.GeradorCenariosApi

    suite = RobotSuite(name="ApiPrerun")
    suite.tests.create(name="Molde API")

    modifier = gerador_cenarios_api.GeradorCenariosApi(str(JSON_CUSTOM))
    suite.visit(modifier)

    assert len(suite.tests) == 3
    nomes = [t.name for t in suite.tests]
    assert nomes[0].startswith("API01 - ")
    assert nomes[1].startswith("API02 - ")
    assert nomes[2].startswith("API03 - ")
    assert all("API04" not in n for n in nomes)

    primeiro = suite.tests[0]
    assert primeiro.body[0].name == "Executar Cenario API Por ID"
    assert list(primeiro.body[0].args) == ["API01"]
    assert "prerun" in list(primeiro.tags)
