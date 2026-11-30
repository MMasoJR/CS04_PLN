"""
chunking.py
Sprint 4 - Pipeline RAG: chunking inteligente dos documentos técnicos
(manuais, datasheets, fichas de manutenção), preservando coerência semântica
e cabeçalhos técnicos.
"""

import re
from dataclasses import dataclass, field

HEADER_PATTERN = re.compile(
    r"^(#{1,3}\s+.+|(\d+\.)+\s*.+|SEÇÃO\s+\d+.*|[A-ZÀ-Ú\s]{6,60})$",
    re.MULTILINE,
)

MAX_CHUNK_CHARS = 1500
OVERLAP_CHARS = 200


@dataclass
class Chunk:
    id: str
    texto: str
    doc_id: str
    secao: str
    asset_tag: str | None = None
    metadata: dict = field(default_factory=dict)


def _split_by_header(texto: str) -> list[tuple[str, str]]:
    matches = list(HEADER_PATTERN.finditer(texto))
    if not matches:
        return [("Documento", texto.strip())]

    secoes = []
    for i, m in enumerate(matches):
        titulo = m.group().strip()
        inicio = m.end()
        fim = matches[i + 1].start() if i + 1 < len(matches) else len(texto)
        conteudo = texto[inicio:fim].strip()
        if conteudo:
            secoes.append((titulo, conteudo))
    return secoes or [("Documento", texto.strip())]


def _split_by_size(texto: str, max_chars: int = MAX_CHUNK_CHARS, overlap: int = OVERLAP_CHARS) -> list[str]:
    if len(texto) <= max_chars:
        return [texto]

    partes = []
    start = 0
    while start < len(texto):
        end = min(start + max_chars, len(texto))
        corte = texto.rfind(".", start, end)
        if corte == -1 or corte <= start:
            corte = end
        else:
            corte += 1
        partes.append(texto[start:corte].strip())
        start = max(corte - overlap, corte) if corte < len(texto) else corte
        if corte >= len(texto):
            break
    return [p for p in partes if p]


def chunk_document(doc_id: str, texto: str, asset_tag: str | None = None) -> list[Chunk]:
    chunks: list[Chunk] = []
    secoes = _split_by_header(texto)

    contador = 0
    for titulo, conteudo in secoes:
        subpartes = _split_by_size(conteudo)
        for parte in subpartes:
            contador += 1
            chunks.append(
                Chunk(
                    id=f"{doc_id}_chunk{contador:03d}",
                    texto=f"{titulo}\n{parte}" if titulo != "Documento" else parte,
                    doc_id=doc_id,
                    secao=titulo,
                    asset_tag=asset_tag,
                )
            )
    return chunks


def chunk_documents(documentos: dict[str, str], asset_tags: dict[str, str] | None = None) -> list[Chunk]:
    asset_tags = asset_tags or {}
    todos_chunks = []
    for doc_id, texto in documentos.items():
        todos_chunks.extend(chunk_document(doc_id, texto, asset_tags.get(doc_id)))
    return todos_chunks
