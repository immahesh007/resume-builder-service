import asyncio
import logging
import subprocess
import tempfile
from pathlib import Path

from fastapi import HTTPException

logger = logging.getLogger(__name__)

LOG_TAIL_LINES = 50


def _run_xelatex(tex_source: str) -> bytes:
    with tempfile.TemporaryDirectory() as tmpdir:
        tex_file = Path(tmpdir) / "resume.tex"
        tex_file.write_text(tex_source, encoding="utf-8")

        for pass_num in (1, 2):
            result = subprocess.run(
                [
                    "xelatex",
                    "-interaction=nonstopmode",
                    f"-output-directory={tmpdir}",
                    str(tex_file),
                ],
                capture_output=True,
                text=True,
                cwd=tmpdir,
            )
            if result.returncode != 0:
                log_text = result.stdout + result.stderr
                log_tail = "\n".join(log_text.splitlines()[-LOG_TAIL_LINES:])
                logger.error("xelatex pass %d failed (exit %d):\n%s", pass_num, result.returncode, log_tail)
                raise HTTPException(
                    status_code=422,
                    detail={"detail": "LaTeX compile failed", "log": log_tail},
                )

        pdf_file = Path(tmpdir) / "resume.pdf"
        if not pdf_file.exists():
            raise HTTPException(
                status_code=422,
                detail={"detail": "LaTeX compile failed", "log": "PDF not produced despite zero exit code."},
            )

        return pdf_file.read_bytes()


async def compile_latex(tex_source: str) -> bytes:
    return await asyncio.to_thread(_run_xelatex, tex_source)
