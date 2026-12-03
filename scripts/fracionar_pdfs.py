"""Divide PDFs em até 10 partes, cada uma abaixo de 10 MB.

Embutido no plugin do gabinete a partir do PDFdivididor10. Sem opções, processa a pasta de
entrada inteira e move os originais para `PDFs processados`. Com `--file` e
`--manter-original`, divide só aquele PDF e não toca no arquivo de origem: é o modo que as
skills `minutar` e `revisar-minuta` usam (`referencias/fracionamento-de-autos.md`).

Depende de `pypdf`. Rode com `uv run --with pypdf python3 fracionar_pdfs.py ...` ou num Python
que já tenha a biblioteca.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from zipfile import ZipFile

from pypdf import PdfReader, PdfWriter


METADATA_FILENAME = ".pdfdivididor.json"
EXTRACTED_ROOT_PREFIX = "_pdfdivididor_extraidos_"
PROCESSED_DIRNAME = "PDFs processados"
INVALID_PATH_CHARS = re.compile(r'[<>:"/\\|?*]+')
DEFAULT_MAX_SIZE_MB = 10.0
DEFAULT_MAX_PARTS = 10


def max_size_to_bytes(max_size_mb: float) -> int:
    """Converte MB para o limite maximo em bytes com 1 bit a menos.

    Para 10 MB (10.000.000 bytes = 80.000.000 bits), 1 bit a menos equivale a
    79.999.999 bits, ou seja, 9.999.999 bytes inteiros (estritamente < 10 MB
    tanto em decimal quanto em MiB binario).
    """
    total_bits = int(max_size_mb * 1_000_000 * 8) - 1
    return max(1, total_bits // 8)


@dataclass
class ProcessResult:
    source: Path
    output_dir: Path
    total_pages: int
    parts_written: int
    kept_original: bool
    skipped_existing: bool
    max_part_bytes: int = 0


@dataclass
class ArchiveExtraction:
    zip_path: Path
    extracted_dir: Path
    moved_pdfs: list[Path]


@dataclass
class CleanupResult:
    moved_source_pdfs: int
    moved_zip_files: int
    deleted_extracted_dirs: int
    errors: list[str]


def sanitize_name(name: str) -> str:
    cleaned = INVALID_PATH_CHARS.sub("_", name).strip().rstrip(".")
    return cleaned or "arquivo"


def get_default_downloads_dir() -> Path:
    if sys.platform == "win32":
        # Respeita Downloads redirecionado pelo Windows, inclusive ao OneDrive.
        try:
            import winreg

            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders",
            ) as key:
                value, _ = winreg.QueryValueEx(
                    key, "{374DE290-123F-4565-9164-39C4925E467B}"
                )
            if value:
                return Path(os.path.expandvars(value))
        except OSError:
            pass
    return Path.home() / "Downloads"


def make_unique_path(target: Path) -> Path:
    if not target.exists():
        return target

    suffix = target.suffix
    stem = target.stem
    parent = target.parent
    index = 2

    while True:
        candidate = parent / f"{stem}_{index}{suffix}"
        if not candidate.exists():
            return candidate
        index += 1


def make_unique_dir(target: Path) -> Path:
    if not target.exists():
        return target

    parent = target.parent
    name = target.name
    index = 2

    while True:
        candidate = parent / f"{name}_{index}"
        if not candidate.exists():
            return candidate
        index += 1


def path_key(path: Path) -> str:
    return str(path.resolve()).lower()


def path_is_within(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def compute_part_count(
    total_pages: int,
    pages_per_part: int,
    max_parts: int = DEFAULT_MAX_PARTS,
) -> int:
    """Calcula o numero inicial de partes (limitado a ``max_parts``).

    Nao exige que cada parte fique restrita a ``pages_per_part`` quando o PDF
    e grande: prioriza respeitar o teto de ``max_parts`` (padrao: 10 partes)
    e o gate de tamanho em bytes.
    """
    if total_pages <= 0:
        return 1
    parts = -(-total_pages // pages_per_part)  # divisao com teto
    if max_parts > 0:
        parts = min(parts, max_parts)
    return max(1, min(parts, total_pages))


def metadata_path(output_dir: Path) -> Path:
    return output_dir / METADATA_FILENAME


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def find_verified_output(output_root: Path, source_hash: str, settings: dict) -> Path | None:
    """Reconhece somente saídas da mesma entrada e configuração, ainda intactas."""
    for meta in output_root.glob(f"*/{METADATA_FILENAME}"):
        try:
            data = json.loads(meta.read_text(encoding="utf-8"))
            if data.get("source_sha256") != source_hash or data.get("settings") != settings:
                continue
            expected = data["output_sha256"]
            if not expected or len(expected) != data["parts_written"]:
                continue
            actual_names = {p.name for p in meta.parent.glob("*.pdf")}
            if actual_names != set(expected):
                continue
            if all(file_sha256(meta.parent / name) == digest for name, digest in expected.items()):
                return meta.parent
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return None


def output_dir_is_processed(output_dir: Path) -> bool:
    if metadata_path(output_dir).exists():
        return True
    return any(output_dir.glob("*.pdf"))


def clear_existing_output(output_dir: Path) -> None:
    for pdf_file in output_dir.glob("*.pdf"):
        pdf_file.unlink()
    metadata_file = metadata_path(output_dir)
    if metadata_file.exists():
        metadata_file.unlink()


def prepare_output_dir(output_dir: Path, overwrite: bool) -> bool:
    if not output_dir.exists():
        output_dir.mkdir(parents=True, exist_ok=True)
        return False

    if overwrite:
        clear_existing_output(output_dir)
        return False

    return output_dir_is_processed(output_dir)


def serialize_range(reader: PdfReader, start: int, end: int) -> bytes:
    writer = PdfWriter()
    for page_number in range(start, end):
        writer.add_page(reader.pages[page_number])
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def max_fitting_end(
    reader: PdfReader,
    cur: int,
    upper_end: int,
    max_bytes: int,
) -> tuple[int, bytes]:
    """Encontra por busca binaria o maior ``end`` em ``[cur + 1, upper_end]``
    cujo PDF serializado tenha tamanho ``<= max_bytes``.
    """
    lo = cur + 1
    hi = upper_end
    best_mid = lo
    best_data: bytes | None = None

    while lo <= hi:
        mid = (lo + hi) // 2
        candidate_data = serialize_range(reader, cur, mid)
        if len(candidate_data) <= max_bytes:
            best_mid = mid
            best_data = candidate_data
            lo = mid + 1
        else:
            hi = mid - 1

    if best_data is None:
        best_data = serialize_range(reader, cur, best_mid)

    return best_mid, best_data


def _run_pass(
    reader: PdfReader,
    target_parts: int,
    max_bytes: int,
    extra_pages_per_part: int = 0,
) -> list[tuple[int, int, bytes]]:
    total_pages = len(reader.pages)
    parts: list[tuple[int, int, bytes]] = []
    cur = 0
    rem_parts = max(1, target_parts)

    while cur < total_pages:
        rem_pages = total_pages - cur
        if rem_parts <= 1:
            ideal_end = total_pages
        else:
            ideal_pages = -(-rem_pages // rem_parts) + extra_pages_per_part
            ideal_end = min(total_pages, cur + ideal_pages)

        data = serialize_range(reader, cur, ideal_end)
        if len(data) <= max_bytes or (ideal_end - cur) <= 1:
            parts.append((cur, ideal_end, data))
            cur = ideal_end
            rem_parts = max(1, rem_parts - 1)
            continue

        best_mid, best_data = max_fitting_end(reader, cur, ideal_end - 1, max_bytes)
        parts.append((cur, best_mid, best_data))
        cur = best_mid
        rem_parts = max(1, rem_parts - 1)

    return parts


def split_pdf_respecting_limits(
    reader: PdfReader,
    target_parts: int,
    max_bytes: int,
    max_parts: int = DEFAULT_MAX_PARTS,
) -> list[tuple[int, int, bytes]]:
    """Divide o PDF buscando ``target_parts`` partes (no maximo ``max_parts``
    quando possivel), ajustando livremente a quantidade de paginas por parte
    para garantir que nenhum arquivo de saida ultrapasse ``max_bytes``.
    """
    total_pages = len(reader.pages)
    if total_pages <= 0:
        return [(0, 0, serialize_range(reader, 0, 0))]

    parts = _run_pass(reader, target_parts, max_bytes, extra_pages_per_part=0)
    allowed_parts = max(target_parts, max_parts) if max_parts > 0 else target_parts

    if len(parts) <= allowed_parts:
        return parts

    # Caso paginas finais muito pesadas tenham forcado mais partes do que
    # allowed_parts, permite que as partes iniciais mais leves absorvam mais
    # paginas (sempre respeitando max_bytes) para caber em allowed_parts.
    lo_extra = 1
    hi_extra = total_pages
    best_parts = parts

    while lo_extra <= hi_extra:
        mid_extra = (lo_extra + hi_extra) // 2
        candidate = _run_pass(reader, allowed_parts, max_bytes, extra_pages_per_part=mid_extra)
        if len(candidate) <= allowed_parts:
            best_parts = candidate
            hi_extra = mid_extra - 1
        else:
            lo_extra = mid_extra + 1

    return best_parts


def write_metadata(
    source: Path,
    output_dir: Path,
    total_pages: int,
    pages_per_part: int,
    min_pages_to_split: int,
    parts_written: int,
    kept_original: bool,
    max_bytes: int,
    max_part_bytes: int,
    max_parts: int,
    source_hash: str,
    settings: dict,
) -> None:
    metadata = {
        "source_name": source.name,
        "source_path": str(source.resolve()),
        "total_pages": total_pages,
        "pages_per_part": pages_per_part,
        "min_pages_to_split": min_pages_to_split,
        "max_parts_target": max_parts,
        "max_bytes_limit": max_bytes,
        "max_part_bytes": max_part_bytes,
        "parts_written": parts_written,
        "kept_original": kept_original,
        "source_sha256": source_hash,
        "settings": settings,
        "output_sha256": {path.name: file_sha256(path) for path in output_dir.glob("*.pdf")},
    }
    metadata_path(output_dir).write_text(
        json.dumps(metadata, ensure_ascii=True, indent=2),
        encoding="utf-8",
    )


def process_pdf(
    pdf_path: Path,
    output_root: Path,
    pages_per_part: int,
    min_pages_to_split: int,
    overwrite: bool,
    num_parts: int | None = None,
    max_parts: int = DEFAULT_MAX_PARTS,
    max_bytes: int = max_size_to_bytes(DEFAULT_MAX_SIZE_MB),
) -> ProcessResult:
    safe_stem = sanitize_name(pdf_path.stem)
    source_size = pdf_path.stat().st_size

    reader = PdfReader(str(pdf_path))
    total_pages = len(reader.pages)

    effective_max_parts = num_parts if (num_parts is not None and num_parts > 0) else max_parts
    source_hash = file_sha256(pdf_path)
    settings = {
        "pages_per_part": pages_per_part,
        "min_pages_to_split": min_pages_to_split,
        "max_parts": max_parts,
        "num_parts": num_parts,
        "max_bytes": max_bytes,
    }
    if not overwrite:
        verified_output = find_verified_output(output_root, source_hash, settings)
        if verified_output:
            return ProcessResult(
                source=pdf_path, output_dir=verified_output, total_pages=total_pages,
                parts_written=0, kept_original=False, skipped_existing=True,
                max_part_bytes=max((p.stat().st_size for p in verified_output.glob("*.pdf")), default=0),
            )

    if num_parts is not None and num_parts > 0:
        initial_part_count = min(num_parts, max(1, total_pages))
    elif total_pages < min_pages_to_split and source_size <= max_bytes:
        initial_part_count = 1
    else:
        parts_by_pages = compute_part_count(total_pages, pages_per_part, effective_max_parts)
        parts_by_size = max(1, -(-source_size // max_bytes))
        initial_part_count = min(max(1, total_pages), max(parts_by_pages, parts_by_size))
        if effective_max_parts > 0 and parts_by_size <= effective_max_parts:
            initial_part_count = min(initial_part_count, effective_max_parts)

    if initial_part_count <= 1 and source_size <= max_bytes:
        pdf_output_dir = output_root / f"{safe_stem}-1partes"
        if pdf_output_dir.exists() and not overwrite:
            pdf_output_dir = make_unique_dir(pdf_output_dir)
        skipped_existing = prepare_output_dir(pdf_output_dir, overwrite)
        if skipped_existing:
            return ProcessResult(
                source=pdf_path,
                output_dir=pdf_output_dir,
                total_pages=total_pages,
                parts_written=0,
                kept_original=False,
                skipped_existing=True,
                max_part_bytes=source_size,
            )
        target = pdf_output_dir / pdf_path.name
        shutil.copy2(pdf_path, target)
        write_metadata(
            pdf_path,
            pdf_output_dir,
            total_pages,
            pages_per_part,
            min_pages_to_split,
            1,
            True,
            max_bytes,
            source_size,
            effective_max_parts,
            source_hash,
            settings,
        )
        return ProcessResult(
            source=pdf_path,
            output_dir=pdf_output_dir,
            total_pages=total_pages,
            parts_written=1,
            kept_original=True,
            skipped_existing=False,
            max_part_bytes=source_size,
        )

    parts = split_pdf_respecting_limits(
        reader=reader,
        target_parts=initial_part_count,
        max_bytes=max_bytes,
        max_parts=effective_max_parts,
    )
    part_count = len(parts)
    pdf_output_dir = output_root / f"{safe_stem}-{part_count}partes"
    if pdf_output_dir.exists() and not overwrite:
        pdf_output_dir = make_unique_dir(pdf_output_dir)
    skipped_existing = prepare_output_dir(pdf_output_dir, overwrite)

    if skipped_existing:
        return ProcessResult(
            source=pdf_path,
            output_dir=pdf_output_dir,
            total_pages=total_pages,
            parts_written=0,
            kept_original=False,
            skipped_existing=True,
            max_part_bytes=max((len(d) for _, _, d in parts), default=0),
        )

    width = max(2, len(str(part_count)))
    max_part_bytes = 0

    for index, (start, end, data) in enumerate(parts, start=1):
        filename = f"{safe_stem}_part{index:0{width}d}_p{start + 1:04d}-{end:04d}.pdf"
        target_file = pdf_output_dir / filename
        target_file.write_bytes(data)
        if len(data) > max_part_bytes:
            max_part_bytes = len(data)

    write_metadata(
        pdf_path,
        pdf_output_dir,
        total_pages,
        pages_per_part,
        min_pages_to_split,
        part_count,
        False,
        max_bytes,
        max_part_bytes,
        effective_max_parts,
        source_hash,
        settings,
    )
    return ProcessResult(
        source=pdf_path,
        output_dir=pdf_output_dir,
        total_pages=total_pages,
        parts_written=part_count,
        kept_original=False,
        skipped_existing=False,
        max_part_bytes=max_part_bytes,
    )


def find_zip_archives(input_dir: Path, recurse: bool, excluded_dirs: list[Path]) -> list[Path]:
    pattern = "**/*.zip" if recurse else "*.zip"
    results: list[Path] = []

    for path in input_dir.glob(pattern):
        if not path.is_file():
            continue
        if any(path_is_within(path, excluded_dir) for excluded_dir in excluded_dirs):
            continue
        results.append(path)

    return sorted(results, key=lambda item: str(item).lower())


def extract_archives(
    input_dir: Path,
    recurse: bool,
    excluded_dirs: list[Path],
) -> tuple[Path | None, list[ArchiveExtraction], list[str]]:
    zip_files = find_zip_archives(input_dir, recurse, excluded_dirs)
    if not zip_files:
        return None, [], []

    extraction_root = Path(tempfile.mkdtemp(prefix=EXTRACTED_ROOT_PREFIX, dir=input_dir))
    archive_jobs: list[ArchiveExtraction] = []
    errors: list[str] = []

    for zip_path in zip_files:
        extracted_dir = make_unique_dir(extraction_root / sanitize_name(zip_path.stem))
        extracted_dir.mkdir(parents=True, exist_ok=True)

        try:
            with ZipFile(zip_path) as zip_file:
                zip_file.extractall(extracted_dir)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"[ERRO] {zip_path.name}: falha ao descompactar ({exc})")
            continue

        moved_pdfs: list[Path] = []
        try:
            pdf_candidates = sorted(
                [path for path in extracted_dir.rglob("*.pdf") if path.is_file()],
                key=lambda item: str(item).lower(),
            )
            for pdf_candidate in pdf_candidates:
                target = make_unique_path(input_dir / pdf_candidate.name)
                shutil.move(str(pdf_candidate), str(target))
                moved_pdfs.append(target)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"[ERRO] {zip_path.name}: falha ao mover PDFs extraidos ({exc})")

        archive_jobs.append(
            ArchiveExtraction(
                zip_path=zip_path,
                extracted_dir=extracted_dir,
                moved_pdfs=moved_pdfs,
            )
        )

    return extraction_root, archive_jobs, errors


def iter_input_pdfs(input_dir: Path, recurse: bool, excluded_dirs: list[Path]) -> list[Path]:
    pattern = "**/*.pdf" if recurse else "*.pdf"
    results: list[Path] = []

    for path in input_dir.glob(pattern):
        if not path.is_file():
            continue
        if any(path_is_within(path, excluded_dir) for excluded_dir in excluded_dirs):
            continue
        results.append(path)

    return sorted(results, key=lambda item: str(item).lower())


def cleanup_sources(
    source_pdfs: list[Path],
    archive_jobs: list[ArchiveExtraction],
    extraction_root: Path | None,
    processed_dir: Path,
) -> CleanupResult:
    errors: list[str] = []
    moved_source_pdfs = 0
    moved_zip_files = 0
    deleted_extracted_dirs = 0

    unique_source_pdfs: list[Path] = []
    seen_sources: set[str] = set()
    for source_pdf in source_pdfs:
        key = path_key(source_pdf)
        if key in seen_sources:
            continue
        seen_sources.add(key)
        unique_source_pdfs.append(source_pdf)

    source_keys = {path_key(source_pdf) for source_pdf in unique_source_pdfs}

    def move_to_processed(path: Path) -> None:
        processed_dir.mkdir(parents=True, exist_ok=True)
        target = make_unique_path(processed_dir / path.name)
        shutil.move(str(path), str(target))

    for source_pdf in unique_source_pdfs:
        try:
            if source_pdf.exists():
                move_to_processed(source_pdf)
                moved_source_pdfs += 1
        except Exception as exc:  # noqa: BLE001
            errors.append(
                f"[ERRO] {source_pdf.name}: falha ao mover PDF original para processados ({exc})"
            )

    for archive_job in archive_jobs:
        if not archive_job.moved_pdfs:
            continue
        if not all(path_key(pdf_path) in source_keys for pdf_path in archive_job.moved_pdfs):
            continue
        try:
            if archive_job.zip_path.exists():
                move_to_processed(archive_job.zip_path)
                moved_zip_files += 1
        except Exception as exc:  # noqa: BLE001
            errors.append(
                f"[ERRO] {archive_job.zip_path.name}: falha ao mover ZIP para processados ({exc})"
            )

    if extraction_root and extraction_root.exists():
        try:
            deleted_extracted_dirs = len(archive_jobs)
            shutil.rmtree(extraction_root)
        except Exception as exc:  # noqa: BLE001
            errors.append(
                f"[ERRO] {extraction_root.name}: falha ao excluir pastas descompactadas ({exc})"
            )

    return CleanupResult(
        moved_source_pdfs=moved_source_pdfs,
        moved_zip_files=moved_zip_files,
        deleted_extracted_dirs=deleted_extracted_dirs,
        errors=errors,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Descompacta ZIPs, move PDFs para a pasta de entrada, divide os PDFs "
            "em ate 10 partes (ajustando as paginas para que nenhum arquivo de saida "
            "ultrapasse 10 MB menos 1 bit) e move os originais para a "
            f"pasta '{PROCESSED_DIRNAME}'."
        )
    )
    parser.add_argument(
        "--input-dir",
        help="Pasta com os PDFs e ZIPs de entrada. Padrao: Downloads do usuario.",
    )
    parser.add_argument(
        "--output-dir",
        help="Pasta raiz de saida. Padrao: ~/Downloads/PDFdivididos.",
    )
    parser.add_argument(
        "--pages-per-part",
        type=int,
        default=100,
        help=(
            "Referencia inicial de paginas por parte (nao trava em 100 paginas "
            "quando o PDF precisa caber em ate --max-parts ou se ajustar ao gate de tamanho). "
            "Padrao: 100."
        ),
    )
    parser.add_argument(
        "--min-pages-to-split",
        type=int,
        default=100,
        help=(
            "PDFs com menos paginas que esse valor (e dentro do limite de tamanho) "
            "sao mantidos inteiros. Padrao: 100."
        ),
    )
    parser.add_argument(
        "--max-parts",
        type=int,
        default=DEFAULT_MAX_PARTS,
        help=(
            "Numero maximo de partes desejado por PDF (ajustando o numero de paginas "
            "por parte livremente, desde que respeitado o limite de tamanho). Padrao: 10."
        ),
    )
    parser.add_argument(
        "--max-size-mb",
        type=float,
        default=DEFAULT_MAX_SIZE_MB,
        help=(
            "Tamanho maximo permitido por arquivo PDF de saida em MB "
            "(aplica 1 bit a menos: ex. 10 MB -> 9.999.999 bytes). Padrao: 10."
        ),
    )
    parser.add_argument(
        "--parts",
        type=int,
        default=None,
        help="Numero exato de partes para dividir o PDF (respeitando o gate de tamanho).",
    )
    parser.add_argument(
        "--file",
        help="Processa apenas o PDF especificado (caminho completo ou termo/nome de arquivo dentro de input-dir).",
    )
    parser.add_argument(
        "--recurse",
        action="store_true",
        help="Busca ZIPs e PDFs recursivamente dentro da pasta de entrada.",
    )
    parser.add_argument(
        "--manter-original",
        action="store_true",
        help=(
            "Com --file e --output-dir, deixa o PDF de origem onde está, sem movê-lo para "
            f"'{PROCESSED_DIRNAME}'. Sem --input-dir, a entrada é a pasta do próprio PDF."
        ),
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Refaz a saida mesmo se a pasta do PDF ja estiver pronta.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.pages_per_part < 1:
        print("--pages-per-part precisa ser maior que zero.", file=sys.stderr)
        return 2
    if args.min_pages_to_split < 1:
        print("--min-pages-to-split precisa ser maior que zero.", file=sys.stderr)
        return 2
    if args.max_parts < 1:
        print("--max-parts precisa ser maior que zero.", file=sys.stderr)
        return 2
    if args.parts is not None and args.parts < 1:
        print("--parts precisa ser maior que zero.", file=sys.stderr)
        return 2
    if args.max_size_mb <= 0:
        print("--max-size-mb precisa ser maior que zero.", file=sys.stderr)
        return 2

    if args.manter_original and not (args.file and args.output_dir):
        print("--manter-original exige --file e --output-dir.", file=sys.stderr)
        return 2

    max_bytes = max_size_to_bytes(args.max_size_mb)

    if args.input_dir:
        input_dir = Path(args.input_dir).expanduser().resolve()
    elif args.manter_original and Path(args.file).expanduser().is_file():
        input_dir = Path(args.file).expanduser().resolve().parent
    else:
        input_dir = get_default_downloads_dir().resolve()
    if not input_dir.exists() or not input_dir.is_dir():
        print(f"Pasta de entrada invalida: {input_dir}", file=sys.stderr)
        return 2

    output_dir = (
        Path(args.output_dir).expanduser().resolve()
        if args.output_dir
        else input_dir / "PDFdivididos"
    )
    output_dir.mkdir(parents=True, exist_ok=True)

    processed_dir = input_dir / PROCESSED_DIRNAME
    excluded_dirs = [output_dir, processed_dir]
    error_count = 0

    if args.file:
        file_arg = Path(args.file).expanduser()
        query_norm = re.sub(r"\D+", "", args.file)
        if file_arg.is_file():
            pdfs = [file_arg.resolve()]
        elif (input_dir / file_arg).is_file():
            pdfs = [(input_dir / file_arg).resolve()]
        elif (processed_dir / file_arg).is_file():
            pdfs = [(processed_dir / file_arg).resolve()]
        else:
            candidates = iter_input_pdfs(input_dir, args.recurse, excluded_dirs)
            if not candidates or args.overwrite:
                if processed_dir.exists():
                    candidates = candidates + iter_input_pdfs(processed_dir, args.recurse, [])
            matched = [
                p
                for p in candidates
                if args.file.lower() in p.name.lower()
                or (query_norm and query_norm in re.sub(r"\D+", "", p.name))
            ]
            if not matched:
                print(f"Nenhum PDF correspondente a '{args.file}' encontrado.", file=sys.stderr)
                return 1
            pdfs = matched
        archive_jobs = []
        extraction_root = None
    else:
        extraction_root, archive_jobs, preprocess_errors = extract_archives(
            input_dir=input_dir,
            recurse=args.recurse,
            excluded_dirs=[output_dir, processed_dir],
        )

        for error_message in preprocess_errors:
            error_count += 1
            print(error_message, file=sys.stderr)

        for archive_job in archive_jobs:
            if archive_job.moved_pdfs:
                print(
                    f"[ZIP] {archive_job.zip_path.name}: {len(archive_job.moved_pdfs)} PDFs movidos "
                    f"para '{input_dir}'."
                )
            else:
                print(f"[ZIP] {archive_job.zip_path.name}: nenhum PDF encontrado para mover.")

        if extraction_root:
            excluded_dirs.append(extraction_root)

        pdfs = iter_input_pdfs(input_dir, args.recurse, excluded_dirs)

    if not pdfs:
        cleanup_result = cleanup_sources([], archive_jobs, extraction_root, processed_dir)
        for error_message in cleanup_result.errors:
            error_count += 1
            print(error_message, file=sys.stderr)

        print("Nenhum PDF encontrado para processar.")
        return 0 if error_count == 0 else 1

    processed_count = 0
    skipped_count = 0
    sources_to_archive: list[Path] = []

    for pdf_path in pdfs:
        try:
            result = process_pdf(
                pdf_path=pdf_path,
                output_root=output_dir,
                pages_per_part=args.pages_per_part,
                min_pages_to_split=args.min_pages_to_split,
                overwrite=args.overwrite,
                num_parts=args.parts,
                max_parts=args.max_parts,
                max_bytes=max_bytes,
            )
        except Exception as exc:  # noqa: BLE001
            error_count += 1
            print(f"[ERRO] {pdf_path.name}: {exc}", file=sys.stderr)
            continue

        if not args.manter_original and not path_is_within(result.source, processed_dir):
            sources_to_archive.append(result.source)

        if result.skipped_existing:
            skipped_count += 1
            print(
                f"[SKIP] {result.source.name}: pasta '{result.output_dir.name}' ja existe "
                "e foi conferida para o mesmo conteudo e configuracao."
            )
            continue

        processed_count += 1
        max_mb = result.max_part_bytes / 1_000_000
        if result.kept_original:
            print(
                f"[OK] {result.source.name}: {result.total_pages} paginas, mantido sem dividir "
                f"em '{result.output_dir.name}' ({result.max_part_bytes:,} bytes / {max_mb:.2f} MB)."
            )
        else:
            print(
                f"[OK] {result.source.name}: {result.total_pages} paginas, "
                f"{result.parts_written} partes em '{result.output_dir.name}' "
                f"(maior parte: {result.max_part_bytes:,} bytes / {max_mb:.2f} MB, limite: {max_bytes:,} bytes)."
            )
            if result.max_part_bytes > max_bytes:
                print(
                    f"[AVISO] {result.source.name}: ha pagina isolada acima do limite; "
                    "a divisao por paginas nao consegue reduzir essa parte."
                )

    cleanup_result = cleanup_sources(
        sources_to_archive, archive_jobs, extraction_root, processed_dir
    )
    for error_message in cleanup_result.errors:
        error_count += 1
        print(error_message, file=sys.stderr)

    print(
        f"Arquivamento: {cleanup_result.moved_source_pdfs} PDFs originais movidos, "
        f"{cleanup_result.moved_zip_files} ZIPs movidos para '{processed_dir}', "
        f"{cleanup_result.deleted_extracted_dirs} pastas descompactadas removidas."
    )
    print(
        f"Processados agora: {processed_count}. "
        f"Ignorados por ja existirem: {skipped_count}. "
        f"Com erro: {error_count}. Pasta de saida: {output_dir}"
    )
    return 0 if error_count == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
