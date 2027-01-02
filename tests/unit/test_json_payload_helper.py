"""Testes unitários para resources/libs/json_payload_helper.py."""

import json
from pathlib import Path
import sys

import pytest

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "resources" / "libs"))

import json_payload_helper as helper


BASE_JSON = ROOT_DIR / "resources" / "data" / "arq_json" / "objeto_base.json"
SCHEMA_CRIADO = ROOT_DIR / "resources" / "data" / "arq_json" / "schemas" / "objeto_criado_schema.json"
SCHEMA_404 = ROOT_DIR / "resources" / "data" / "arq_json" / "schemas" / "erro_nao_encontrado_schema.json"
CENARIOS_CUSTOM = ROOT_DIR / "resources" / "data" / "arq_json" / "cenarios_objetos_custom.json"
CRUD_JSON = ROOT_DIR / "resources" / "data" / "arq_json" / "crud_objetos.json"


def test_montar_payload_aplica_overrides_aninhados_e_preserva_tipos():
    payload = helper.montar_payload_json(
        str(BASE_JSON),
        overrides={
            "name": "Mouse Pro",
            "data.year": 2028,
            "data.price": 299.95,
            "data.inStock": False,
            "data.tags": ["gamer", "sem-fio"],
            "data.specs.ramGb": 0,
            "data.specs.color": "preto",
            "data.discount": None,
        },
        remove_fields=["data.specs.storageGb"],
    )

    assert payload["name"] == "Mouse Pro"
    assert type(payload["data"]["year"]) is int and payload["data"]["year"] == 2028
    assert type(payload["data"]["price"]) is float and payload["data"]["price"] == 299.95
    assert type(payload["data"]["inStock"]) is bool and payload["data"]["inStock"] is False
    assert payload["data"]["tags"] == ["gamer", "sem-fio"]
    assert type(payload["data"]["specs"]["ramGb"]) is int and payload["data"]["specs"]["ramGb"] == 0
    assert payload["data"]["specs"]["color"] == "preto"
    assert payload["data"]["discount"] is None
    assert "storageGb" not in payload["data"]["specs"]


def test_montar_payload_aceita_strings_json_vindas_do_robot():
    payload = helper.montar_payload_json(
        str(BASE_JSON),
        overrides='{"name": "Via String", "data.inStock": false, "data.price": 150}',
        remove_fields='["data.tags", "data.discount"]',
    )

    assert payload["name"] == "Via String"
    assert payload["data"]["inStock"] is False
    assert payload["data"]["price"] == 150
    assert "tags" not in payload["data"]
    assert "discount" not in payload["data"]


def test_montar_payload_nao_altera_arquivo_base_original():
    original_antes = json.loads(BASE_JSON.read_text(encoding="utf-8"))
    helper.montar_payload_json(str(BASE_JSON), overrides={"name": "Alterado"}, remove_fields=["data.tags"])
    original_depois = json.loads(BASE_JSON.read_text(encoding="utf-8"))
    assert original_antes == original_depois


def test_validar_campos_e_tipos_rejeita_bool_no_lugar_de_int():
    resposta = {"id": 101, "name": "Item", "data": {"inStock": 1}}
    with pytest.raises(AssertionError, match="tipo esperado bool"):
        helper.validar_campos_e_tipos_json(resposta, {"data.inStock": True})


def test_validar_campos_e_tipos_rejeita_string_no_lugar_de_numero():
    resposta = {"id": 101, "name": "Item", "data": {"year": "2027"}}
    with pytest.raises(AssertionError, match="tipo esperado int"):
        helper.validar_campos_e_tipos_json(resposta, {"data.year": 2027})


def test_validar_campos_e_tipos_rejeita_campo_removido_presente():
    resposta = {"id": 101, "name": "Item", "data": {"tags": ["a"]}}
    with pytest.raises(AssertionError, match="não deveria existir"):
        helper.validar_campos_e_tipos_json(resposta, {"name": "Item"}, campos_ausentes=["data.tags"])


def test_validar_contrato_json_schema_aprova_e_rejeita_violacoes():
    valido = {
        "id": 101,
        "name": "Notebook",
        "data": {"year": 2027, "price": 4500.5, "inStock": True, "tags": ["pro"], "discount": None},
    }
    helper.validar_contrato_json_schema(valido, str(SCHEMA_CRIADO))
    helper.validar_contrato_json_schema({}, str(SCHEMA_404))

    invalido = {"id": "nao-e-inteiro", "name": ""}
    with pytest.raises(AssertionError, match="violou o JSON Schema"):
        helper.validar_contrato_json_schema(invalido, str(SCHEMA_CRIADO))

    erro_404_com_lixo = {"unexpected": "campo"}
    with pytest.raises(AssertionError, match="violou o JSON Schema"):
        helper.validar_contrato_json_schema(erro_404_com_lixo, str(SCHEMA_404))


def test_carregar_cenarios_json_filtra_inativos_e_busca_por_id():
    ativos = helper.carregar_cenarios_json(str(CENARIOS_CUSTOM), somente_ativos=True)
    todos = helper.carregar_cenarios_json(str(CENARIOS_CUSTOM), somente_ativos=False)

    assert len(ativos) == 3
    assert len(todos) == 4
    assert all(c["id"] != "API04" for c in ativos)

    encontrado = helper.buscar_cenario_json_por_id(str(CENARIOS_CUSTOM), "API02")
    assert encontrado["overrides"]["data.inStock"] is False

    with pytest.raises(ValueError, match="não encontrado"):
        helper.buscar_cenario_json_por_id(str(CENARIOS_CUSTOM), "INEXISTENTE")


def test_carregar_objeto_json_por_chave():
    cenario = helper.carregar_objeto_json(str(CRUD_JSON), "tablet_crud")
    assert cenario["overrides"]["name"] == "Tablet Pro CRUD"

    with pytest.raises(KeyError, match="não encontrada"):
        helper.carregar_objeto_json(str(CRUD_JSON), "chave_invalida")
