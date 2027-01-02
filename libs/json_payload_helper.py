"""Helper Python para testes de API orientados a dados com JSON tipado.

Substitui abordagens frágeis baseadas em Format String / Replace String por:
- Carregamento de payload base JSON como dict nativo (preservando str, int, float, bool, list, dict, None)
- Aplicação de overrides por dot-notation (ex.: 'data.specs.ramGb': 32)
- Remoção dinâmica de campos opcionais/obrigatórios (ex.: ['data.tags', 'data.discount'])
- Validação automática de valor E tipo real na resposta da API
"""

import ast
import copy
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator


def _normalizar_estrutura(valor: Any, padrao: Any) -> Any:
    """Aceita tanto objetos Python nativos quanto strings serializadas vindas do Robot."""
    if valor is None or valor == "":
        return copy.deepcopy(padrao)
    if isinstance(valor, (dict, list)):
        return copy.deepcopy(valor)
    if isinstance(valor, str):
        texto = valor.strip()
        if not texto:
            return copy.deepcopy(padrao)
        try:
            return json.loads(texto)
        except json.JSONDecodeError:
            return ast.literal_eval(texto)
    return valor


def _definir_por_caminho(alvo: dict, caminho: str, valor: Any) -> None:
    """Define uma chave simples ('name') ou aninhada ('data.specs.ramGb') preservando o tipo."""
    partes = caminho.split(".")
    cursor = alvo
    for parte in partes[:-1]:
        if parte not in cursor or not isinstance(cursor[parte], dict):
            cursor[parte] = {}
        cursor = cursor[parte]
    cursor[partes[-1]] = valor


def _remover_por_caminho(alvo: dict, caminho: str) -> None:
    """Remove uma chave simples ou aninhada ('data.tags') caso exista no payload."""
    partes = caminho.split(".")
    cursor = alvo
    for parte in partes[:-1]:
        if not isinstance(cursor, dict) or parte not in cursor:
            return
        cursor = cursor[parte]
    if isinstance(cursor, dict):
        cursor.pop(partes[-1], None)


def _obter_por_caminho(alvo: dict, caminho: str) -> tuple[bool, Any]:
    """Busca uma chave simples ou aninhada; retorna (encontrou, valor)."""
    partes = caminho.split(".")
    cursor: Any = alvo
    for parte in partes:
        if not isinstance(cursor, dict) or parte not in cursor:
            return False, None
        cursor = cursor[parte]
    return True, cursor


def carregar_objeto_json(caminho_json: str, chave: str = "") -> Any:
    """Lê um arquivo .json; se 'chave' for informada, retorna diretamente aquela seção do JSON."""
    with Path(caminho_json).open(encoding="utf-8") as arquivo:
        dados = json.load(arquivo)
    if chave:
        if chave not in dados:
            raise KeyError(f"Chave '{chave}' não encontrada em '{caminho_json}'.")
        return dados[chave]
    return dados


def carregar_cenarios_json(caminho_json: str, somente_ativos: bool = True) -> list:
    """Carrega cenários de teste de um arquivo .json com tipos nativos (filtrando executar=false)."""
    with Path(caminho_json).open(encoding="utf-8") as arquivo:
        cenarios = json.load(arquivo)
    if somente_ativos:
        return [c for c in cenarios if c.get("executar", True)]
    return cenarios


def buscar_cenario_json_por_id(caminho_json: str, cenario_id: str) -> dict:
    """Busca um cenário específico pelo campo 'id' dentro do arquivo .json."""
    for cenario in carregar_cenarios_json(caminho_json, somente_ativos=False):
        if str(cenario.get("id", "")).strip() == str(cenario_id).strip():
            return cenario
    raise ValueError(f"Cenário '{cenario_id}' não encontrado em '{caminho_json}'.")


def montar_payload_json(caminho_base: str, overrides: Any = None, remove_fields: Any = None) -> dict:
    """Monta o payload final clonando o JSON base, aplicando overrides tipados e removendo campos."""
    with Path(caminho_base).open(encoding="utf-8") as arquivo:
        payload = json.load(arquivo)

    mapa_overrides = _normalizar_estrutura(overrides, {})
    lista_remover = _normalizar_estrutura(remove_fields, [])

    for caminho, valor in mapa_overrides.items():
        _definir_por_caminho(payload, caminho, valor)

    for caminho in lista_remover:
        _remover_por_caminho(payload, caminho)

    return payload


def validar_campos_e_tipos_json(resposta_json: dict, campos_esperados: Any, campos_ausentes: Any = None) -> None:
    """Valida valor E tipo exato (evita ex.: True == 1 ou '10' == 10) e garante campos removidos ausentes."""
    esperados = _normalizar_estrutura(campos_esperados, {})
    ausentes = _normalizar_estrutura(campos_ausentes, [])

    erros = []
    for caminho, valor_esperado in esperados.items():
        existe, valor_real = _obter_por_caminho(resposta_json, caminho)
        if not existe:
            erros.append(f"Campo '{caminho}' ausente na resposta.")
            continue

        # Comparação estrita de tipo (em Python, isinstance(True, int) é True — type() diferencia bool de int)
        tipo_esperado = type(valor_esperado)
        tipo_real = type(valor_real)
        if tipo_real is not tipo_esperado:
            # JSON numérico pode devolver 2899 ou 2899.0 para float inteiro; trata int/float separadamente de bool
            if not (
                {tipo_real, tipo_esperado} == {int, float}
                and float(valor_real) == float(valor_esperado)
            ):
                erros.append(
                    f"Campo '{caminho}': tipo esperado {tipo_esperado.__name__} ({valor_esperado!r}), "
                    f"recebido {tipo_real.__name__} ({valor_real!r})."
                )
                continue

        if valor_real != valor_esperado:
            erros.append(
                f"Campo '{caminho}': valor esperado {valor_esperado!r}, recebido {valor_real!r}."
            )

    for caminho in ausentes:
        existe, valor_real = _obter_por_caminho(resposta_json, caminho)
        if existe:
            erros.append(f"Campo removido '{caminho}' não deveria existir, mas veio com valor {valor_real!r}.")

    if erros:
        raise AssertionError("Falhas na validação de contrato/tipos JSON:\n- " + "\n- ".join(erros))


def validar_contrato_json_schema(resposta_json: Any, caminho_schema: str) -> None:
    """Valida a resposta completa da API contra um arquivo JSON Schema (Draft 2020-12)."""
    with Path(caminho_schema).open(encoding="utf-8") as arquivo:
        schema = json.load(arquivo)

    validator = Draft202012Validator(schema)
    erros = sorted(validator.iter_errors(resposta_json), key=lambda err: list(err.absolute_path))
    if erros:
        detalhes = [
            f"{'.'.join(str(p) for p in err.absolute_path) or '<raiz>'}: {err.message}"
            for err in erros
        ]
        raise AssertionError(
            f"Resposta violou o JSON Schema '{Path(caminho_schema).name}':\n- "
            + "\n- ".join(detalhes)
        )
