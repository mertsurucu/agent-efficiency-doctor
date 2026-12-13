"""Optional local static tokenizer measurement. Requires cached tiktoken dictionaries."""

import json
import sys
from pathlib import Path


def run():
    import tiktoken

    root = Path(__file__).resolve().parents[1]
    result = {}
    for name in ("o200k_base", "cl100k_base"):
        enc = tiktoken.get_encoding(name)
        result[name] = {
            p.name: len(enc.encode_ordinary(p.read_text()))
            for p in [root / "SKILL.md", *sorted((root / "references").glob("*.md"))]
        }
    return dict(
        schema_version="1",
        units="static tokens by encoding",
        source="tiktoken " + tiktoken.__version__,
        status="INCONCLUSIVE",
        value=result,
        warnings=["No inference about server serialization or unmapped models"],
    )


if __name__ == "__main__":

    def offline(event, args):
        if event.startswith("socket."):
            raise PermissionError()

    sys.addaudithook(offline)
    try:
        print(json.dumps(run()))
    except Exception:
        print(
            json.dumps(
                dict(
                    schema_version="1",
                    units="tokens",
                    source="local",
                    status="BLOCKED",
                    value=None,
                    warnings=[
                        "Install optional tiktoken and pre-cache both dictionaries"
                    ],
                )
            )
        )
        sys.exit(2)
