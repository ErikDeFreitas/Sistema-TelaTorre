"""Geometria da parede: numeração dos painéis, zonas válidas e retângulos em pixels reais."""

from __future__ import annotations

import uuid

from telatorre.modelo import Layout, MonitorParede, Retangulo, Zona


def parede_padrao(monitores: list[Retangulo], linhas: int = 2, colunas: int = 2) -> list[MonitorParede]:
    ordenados = sorted(monitores, key=lambda r: (r.x, r.y))
    total_colunas = colunas * len(ordenados)
    parede = []
    for i, ret in enumerate(ordenados):
        numeros = [
            linha * total_colunas + i * colunas + coluna + 1
            for linha in range(linhas)
            for coluna in range(colunas)
        ]
        parede.append(MonitorParede(ret, linhas, colunas, numeros))
    return parede


def localizar_painel(parede: list[MonitorParede], numero: int) -> tuple[int, int, int]:
    for indice, monitor in enumerate(parede):
        if numero in monitor.numeros:
            posicao = monitor.numeros.index(numero)
            return indice, posicao // monitor.colunas, posicao % monitor.colunas
    raise ValueError(f"Painel {numero} não existe.")


def _faixa(inicio: int, tamanho: int, partes: int, primeira: int, ultima: int) -> tuple[int, int]:
    passo = tamanho // partes
    comeco = inicio + primeira * passo
    fim = inicio + tamanho if ultima == partes - 1 else inicio + (ultima + 1) * passo
    return comeco, fim - comeco


def validar_zona(parede: list[MonitorParede], paineis: list[int]) -> str | None:
    if not paineis:
        return "Escolha pelo menos um painel."
    posicoes = []
    for numero in paineis:
        try:
            posicoes.append(localizar_painel(parede, numero))
        except ValueError:
            return f"Painel {numero} não existe."
    if len({p[0] for p in posicoes}) > 1:
        return "A zona precisa ficar dentro de uma tela só."
    linhas = [p[1] for p in posicoes]
    colunas = [p[2] for p in posicoes]
    esperado = {
        (l, c)
        for l in range(min(linhas), max(linhas) + 1)
        for c in range(min(colunas), max(colunas) + 1)
    }
    if esperado != {(p[1], p[2]) for p in posicoes}:
        return "Os painéis precisam formar um retângulo."
    return None


def retangulo_da_zona(parede: list[MonitorParede], paineis: list[int]) -> Retangulo:
    erro = validar_zona(parede, paineis)
    if erro:
        raise ValueError(erro)
    posicoes = [localizar_painel(parede, n) for n in paineis]
    monitor = parede[posicoes[0][0]]
    linhas = [p[1] for p in posicoes]
    colunas = [p[2] for p in posicoes]
    r = monitor.retangulo
    x, largura = _faixa(r.x, r.largura, monitor.colunas, min(colunas), max(colunas))
    y, altura = _faixa(r.y, r.altura, monitor.linhas, min(linhas), max(linhas))
    return Retangulo(x, y, largura, altura)


def todos_paineis(parede: list[MonitorParede]) -> set[int]:
    return {n for m in parede for n in m.numeros}


def paineis_livres(parede: list[MonitorParede], layout: Layout) -> set[int]:
    usados = {n for z in layout.zonas for n in z.paineis}
    return todos_paineis(parede) - usados


def conflitos(layout: Layout) -> list[int]:
    vistos: set[int] = set()
    repetidos: set[int] = set()
    for zona in layout.zonas:
        for n in zona.paineis:
            (repetidos if n in vistos else vistos).add(n)
    return sorted(repetidos)


def parede_confere(parede: list[MonitorParede], monitores_atuais: list[Retangulo]) -> bool:
    esperados = sorted((m.retangulo for m in parede), key=lambda r: (r.x, r.y))
    atuais = sorted(monitores_atuais, key=lambda r: (r.x, r.y))
    return esperados == atuais


def novo_id() -> str:
    return uuid.uuid4().hex


def layout_inicial(parede: list[MonitorParede]) -> Layout:
    grupos = [[1], [5], [2, 6], [3, 7], [4, 8]]
    existentes = todos_paineis(parede)
    zonas = [
        Zona(novo_id(), nome, paineis)
        for nome, paineis in zip("ABCDE", grupos)
        if set(paineis) <= existentes and validar_zona(parede, paineis) is None
    ]
    return Layout("Operação padrão", zonas)
