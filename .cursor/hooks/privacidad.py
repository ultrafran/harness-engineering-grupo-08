"""Evita incorporar correspondencia y registros de clase al contexto del proyecto."""
import json
import sys
from pathlib import PurePosixPath


def verificar(evento):
    ruta = PurePosixPath(evento["file_path"].replace("\\", "/").casefold())
    if (ruta.suffix in {".vtt", ".eml", ".mbox", ".msg"}
            or {"01-correos", "transcripciones"}.intersection(ruta.parts)):
        return {"permission": "deny", "user_message": "Usá un ejemplo sintético en lugar del original."}
    return {"permission": "allow"}


if __name__ == "__main__":
    try:
        print(json.dumps(verificar(json.load(sys.stdin))))
    except (ValueError, KeyError, TypeError, AttributeError):
        print(json.dumps({"permission": "deny"}))
