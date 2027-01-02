"""Pre-run modifier (SuiteVisitor) para gerar 1 Test Case por cenário ativo de um arquivo .json.

Uso na linha de comando:
    robot --prerunmodifier resources/libs/gerador_cenarios_api.py:resources/data/arq_json/cenarios_objetos_custom.json -d results tests/api/test_template_customized/objetos_api_prerun_json.robot
"""

from pathlib import Path
import sys

from robot.api import SuiteVisitor

sys.path.insert(0, str(Path(__file__).resolve().parent))
from json_payload_helper import carregar_cenarios_json


class GeradorCenariosApi(SuiteVisitor):
    """Lê o arquivo .json livre e cria dinamicamente 1 Test Case para cada cenário com executar=true."""

    def __init__(self, caminho_json: str = "resources/data/arq_json/cenarios_objetos_custom.json"):
        self.caminho_json = caminho_json

    def start_suite(self, suite):
        if not suite.tests:
            return

        cenarios = carregar_cenarios_json(self.caminho_json, somente_ativos=True)
        suite.tests.clear()

        for cenario in cenarios:
            test = suite.tests.create(
                name=f"{cenario['id']} - {cenario['nome']}",
                tags=cenario.get("tags", []),
            )
            test.body.create_keyword(
                name="Executar Cenario API Por ID",
                args=[cenario["id"]],
            )


# Alias com o mesmo nome do arquivo .py exigido pelo Robot Framework ao passar argumentos ao --prerunmodifier
gerador_cenarios_api = GeradorCenariosApi
