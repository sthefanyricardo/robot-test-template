"""Pre-run modifier (SuiteVisitor) para gerar 1 Test Case por massa da aba Resumo.

Uso na linha de comando:
    robot --prerunmodifier resources/libs/gerador_massas.py:resources/data/arq_xlsx/massa_checkout_saucedemo.xlsx -d results tests/web/test_template_customized/checkout_planilha_prerun.robot
"""

from pathlib import Path
import sys

from robot.api import SuiteVisitor

# Garante que a biblioteca irmã planilha_massas.py seja encontrada ao importar via --prerunmodifier
sys.path.insert(0, str(Path(__file__).resolve().parent))
from planilha_massas import listar_massas_para_executar


class GeradorMassas(SuiteVisitor):
    """Lê a aba Resumo da planilha e cria dinamicamente 1 Test Case por linha com executar=SIM."""

    def __init__(self, caminho_planilha: str = "resources/data/arq_xlsx/massa_checkout_saucedemo.xlsx"):
        self.caminho_planilha = caminho_planilha

    def start_suite(self, suite):
        # Atua apenas na suíte folha que contém o caso de teste molde
        if not suite.tests:
            return

        massas = listar_massas_para_executar(self.caminho_planilha)
        suite.tests.clear()

        for massa in massas:
            test = suite.tests.create(
                name=f"{massa['id_massa']} - {massa['nome_cenario']}",
                tags=massa["tags_lista"],
            )
            test.setup.config(name="Iniciar Execucao Da Massa")
            test.teardown.config(name="Finalizar Execucao Da Massa")
            test.body.create_keyword(
                name="Executar Cenario De Massa",
                args=[massa["id_massa"]],
            )


# Alias com o mesmo nome do arquivo .py exigido pelo Robot Framework ao passar argumentos ao --prerunmodifier
gerador_massas = GeradorMassas
