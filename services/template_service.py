from pathlib import Path

from jinja2 import Environment, FileSystemLoader

TEMPLATES_DIR = Path(__file__).parent.parent / "templates"

_LATEX_ESCAPE_MAP = {
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}


def latex_escape(value: str) -> str:
    # Backslash must be replaced first to avoid double-escaping subsequent replacements
    value = value.replace("\\", r"\textbackslash{}")
    for char, replacement in _LATEX_ESCAPE_MAP.items():
        value = value.replace(char, replacement)
    return value


def _build_jinja_env() -> Environment:
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        block_start_string="(%",
        block_end_string="%)",
        variable_start_string="((",
        variable_end_string="))",
        comment_start_string="(#",
        comment_end_string="#)",
        autoescape=False,
    )
    env.filters["latex_escape"] = latex_escape
    return env


_jinja_env: Environment = _build_jinja_env()


def render_template(template_id: str, data: dict) -> str:
    template_filename = f"{template_id}.tex.j2"
    if not (TEMPLATES_DIR / template_filename).exists():
        raise ValueError(f"Unknown template_id: {template_id}")
    return _jinja_env.get_template(template_filename).render(**data)
