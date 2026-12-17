"""
Baixa os 13 recursos do módulo TED da API Transferegov e grava cada recurso em CSV.

Dependência:
    pip install requests

Execução:
    python baixar_transferegov.py

Os filtros padrão mantêm o recorte institucional do IPEA:
- programas: sigla_unidade_descentralizadora = IPEA
- planos: sigla_unidade_responsavel_execucao = IPEA
"""

import csv
import time
from pathlib import Path
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


BASE_URL = "https://api.transferegov.gestao.gov.br/ted"
PASTA_SAIDA = Path("transferegov_csv")
TAMANHO_PAGINA = 1000
TIMEOUT = 60

# Para baixar todos os registros, substitua os dois dicionários por {}.
FILTRO_PROGRAMA = {
    "sigla_unidade_descentralizadora": "eq.IPEA",
}
FILTRO_PLANO = {
    "sigla_unidade_responsavel_execucao": "eq.IPEA",
}

ARQUIVOS = {
    "programa": "programa_td.csv",
    "programa_beneficiario": "programa_beneficiarios_td.csv",
    "programa_acao_orcamentaria": "acoes_orcamentarias_td.csv",
    "plano_acao": "plano_acao_td.csv",
    "plano_acao_meta": "plano_acao_meta_td.csv",
    "plano_acao_etapa": "plano_acao_etapa_td.csv",
    "plano_acao_analise": "plano_acao_analise_td.csv",
    "plano_acao_parecer": "plano_acao_parecer_td.csv",
    "termo_execucao": "plano_acao_termo_td.csv",
    "nota_credito": "plano_acao_nota_td.csv",
    "evento": "plano_acao_nota_evento_td.csv",
    "programacao_financeira": "plano_acao_programacao_td.csv",
    "trf": "plano_acao_programacao_trf_td.csv",
}


def criar_sessao() -> requests.Session:
    """Cria uma sessão HTTP com novas tentativas para falhas transitórias."""
    sessao = requests.Session()
    estrategia = Retry(
        total=4,
        backoff_factor=1,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset({"GET"}),
        raise_on_status=False,
    )
    adaptador = HTTPAdapter(max_retries=estrategia)
    sessao.mount("https://", adaptador)
    sessao.mount("http://", adaptador)
    return sessao


def consultar_pagina(
    sessao: requests.Session,
    endpoint: str,
    parametros: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Consulta uma página da API e valida que o retorno seja uma lista."""
    resposta = sessao.get(
        f"{BASE_URL}/{endpoint}",
        params=parametros or {},
        timeout=TIMEOUT,
        headers={"Accept": "application/json"},
    )
    resposta.raise_for_status()
    dados = resposta.json()

    if not isinstance(dados, list):
        raise ValueError(
            f"A API retornou formato inesperado para '{endpoint}': "
            f"{type(dados).__name__}"
        )

    return dados


def consultar_todos(
    sessao: requests.Session,
    endpoint: str,
    filtros: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Percorre todas as páginas do endpoint usando limit e offset."""
    registros: list[dict[str, Any]] = []
    offset = 0

    while True:
        parametros = dict(filtros or {})
        parametros.update({"limit": TAMANHO_PAGINA, "offset": offset})
        pagina = consultar_pagina(sessao, endpoint, parametros)
        registros.extend(pagina)

        print(
            f"  {endpoint}: página iniciando em {offset} "
            f"({len(pagina)} registros)"
        )

        if len(pagina) < TAMANHO_PAGINA:
            break

        offset += TAMANHO_PAGINA
        time.sleep(0.1)

    return registros


def deduplicar_registros(
    registros: list[dict[str, Any]],
    chaves: tuple[str, ...] | None = None,
) -> list[dict[str, Any]]:
    """Remove duplicidades sem eliminar linhas legítimas de entidades filhas."""
    vistos: set[Any] = set()
    resultado: list[dict[str, Any]] = []

    for registro in registros:
        if chaves and all(chave in registro for chave in chaves):
            identificador = tuple(registro[chave] for chave in chaves)
        else:
            identificador = tuple(
                sorted((chave, repr(valor)) for chave, valor in registro.items())
            )

        if identificador not in vistos:
            vistos.add(identificador)
            resultado.append(registro)

    return resultado


def salvar_csv(nome_arquivo: str, registros: list[dict[str, Any]]) -> None:
    """Grava os registros com UTF-8-SIG, compatível com Excel."""
    caminho = PASTA_SAIDA / nome_arquivo
    PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

    if registros:
        campos: list[str] = []
        campos_vistos: set[str] = set()
        for registro in registros:
            for campo in registro:
                if campo not in campos_vistos:
                    campos.append(campo)
                    campos_vistos.add(campo)
    else:
        campos = ["sem_registros"]

    with caminho.open("w", encoding="utf-8-sig", newline="") as arquivo:
        escritor = csv.DictWriter(
            arquivo,
            fieldnames=campos,
            extrasaction="ignore",
        )
        escritor.writeheader()
        escritor.writerows(registros)

    print(f"OK: {caminho} -> {len(registros)} registros")


def executar() -> None:
    sessao = criar_sessao()

    print("1/13 - Programa")
    programas = deduplicar_registros(
        consultar_todos(sessao, "programa", FILTRO_PROGRAMA),
        ("id_programa",),
    )

    beneficiarios: list[dict[str, Any]] = []
    acoes_orcamentarias: list[dict[str, Any]] = []
    planos: list[dict[str, Any]] = []

    print("2/13 a 4/13 - Beneficiários, ações orçamentárias e planos")
    for programa in programas:
        id_programa = programa.get("id_programa")
        if id_programa is None:
            continue

        filtro_programa = {"id_programa": f"eq.{id_programa}"}
        beneficiarios.extend(
            consultar_todos(sessao, "programa_beneficiario", filtro_programa)
        )
        acoes_orcamentarias.extend(
            consultar_todos(sessao, "programa_acao_orcamentaria", filtro_programa)
        )

        filtro_plano = dict(FILTRO_PLANO)
        filtro_plano["id_programa"] = f"eq.{id_programa}"
        planos.extend(consultar_todos(sessao, "plano_acao", filtro_plano))

    planos = deduplicar_registros(planos, ("id_plano_acao",))
    beneficiarios = deduplicar_registros(beneficiarios)
    acoes_orcamentarias = deduplicar_registros(acoes_orcamentarias)

    metas: list[dict[str, Any]] = []
    etapas: list[dict[str, Any]] = []
    analises: list[dict[str, Any]] = []
    pareceres: list[dict[str, Any]] = []
    termos: list[dict[str, Any]] = []
    notas: list[dict[str, Any]] = []
    programacoes: list[dict[str, Any]] = []

    print("5/13 a 12/13 - Entidades vinculadas aos planos")
    for plano in planos:
        id_plano = plano.get("id_plano_acao")
        if id_plano is None:
            continue

        filtro_plano = {"id_plano_acao": f"eq.{id_plano}"}
        metas_plano = consultar_todos(sessao, "plano_acao_meta", filtro_plano)
        metas.extend(metas_plano)
        analises.extend(consultar_todos(sessao, "plano_acao_analise", filtro_plano))
        pareceres.extend(consultar_todos(sessao, "plano_acao_parecer", filtro_plano))
        termos.extend(consultar_todos(sessao, "termo_execucao", filtro_plano))
        notas.extend(consultar_todos(sessao, "nota_credito", filtro_plano))
        programacoes.extend(
            consultar_todos(sessao, "programacao_financeira", filtro_plano)
        )

        for meta in metas_plano:
            id_meta = meta.get("id_meta")
            if id_meta is not None:
                etapas.extend(
                    consultar_todos(
                        sessao,
                        "plano_acao_etapa",
                        {"id_meta": f"eq.{id_meta}"},
                    )
                )

    metas = deduplicar_registros(metas, ("id_meta",))
    etapas = deduplicar_registros(etapas, ("id_etapa",))
    analises = deduplicar_registros(analises, ("id_analise",))
    pareceres = deduplicar_registros(pareceres, ("id_parecer",))
    termos = deduplicar_registros(termos, ("id_termo",))
    notas = deduplicar_registros(notas, ("id_nota",))
    programacoes = deduplicar_registros(programacoes, ("id_programacao",))

    eventos: list[dict[str, Any]] = []
    print("13/13 - Eventos e TRF")
    for nota in notas:
        id_nota = nota.get("id_nota")
        if id_nota is not None:
            eventos.extend(
                consultar_todos(sessao, "evento", {"id_nota": f"eq.{id_nota}"})
            )

    trfs: list[dict[str, Any]] = []
    for programacao in programacoes:
        id_programacao = programacao.get("id_programacao")
        if id_programacao is not None:
            trfs.extend(
                consultar_todos(
                    sessao,
                    "trf",
                    {"id_programacao": f"eq.{id_programacao}"},
                )
            )

    # Não deduplica eventos/TRF por somente id_nota/id_programacao,
    # pois cada nota/programação pode conter várias linhas filhas.
    eventos = deduplicar_registros(eventos)
    trfs = deduplicar_registros(trfs)

    arquivos = {
        "programa_td.csv": programas,
        "programa_beneficiarios_td.csv": beneficiarios,
        "acoes_orcamentarias_td.csv": acoes_orcamentarias,
        "plano_acao_td.csv": planos,
        "plano_acao_meta_td.csv": metas,
        "plano_acao_etapa_td.csv": etapas,
        "plano_acao_analise_td.csv": analises,
        "plano_acao_parecer_td.csv": pareceres,
        "plano_acao_termo_td.csv": termos,
        "plano_acao_nota_td.csv": notas,
        "plano_acao_nota_evento_td.csv": eventos,
        "plano_acao_programacao_td.csv": programacoes,
        "plano_acao_programacao_trf_td.csv": trfs,
    }

    print("Gravando arquivos CSV...")
    for nome_arquivo, registros in arquivos.items():
        salvar_csv(nome_arquivo, registros)

    print(f"Concluído. Arquivos gravados em: {PASTA_SAIDA.resolve()}")


if __name__ == "__main__":
    executar()
