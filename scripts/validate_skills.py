#!/usr/bin/env python3
"""
Validador das skills do Hermes (formato SKILL.md / agentskills.io).

Uso:
    python3 scripts/validate_skills.py

Checa, para cada skills/<nome>/SKILL.md:
  - frontmatter YAML válido e delimitado por ---
  - name em minúsculas, casando com [a-z0-9][a-z0-9._-]* e igual ao nome da pasta
  - description presente (avisa se > 200 chars)
  - metadata.hermes.tags presente e não vazio
  - seções recomendadas no corpo: When to Use, Procedure, Verification
  - blocos de código com cercas (```), balanceados
Sai com código != 0 se houver qualquer ERRO (avisos não quebram o build).
"""
import re, sys, glob, os

try:
    import yaml
except ImportError:
    sys.stderr.write("pyyaml ausente. Instale: pip install pyyaml\n")
    sys.exit(2)

NAME_RE = re.compile(r'^[a-z0-9][a-z0-9._-]*$')
REQUIRED_SECTIONS = ["When to Use", "Procedure", "Verification"]

def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    files = sorted(glob.glob(os.path.join(root, "skills", "*", "SKILL.md")))
    if not files:
        print("Nenhum SKILL.md encontrado em skills/*/")
        return 1

    errors, warnings = 0, 0
    for f in files:
        rel = os.path.relpath(f, root)
        dirname = os.path.basename(os.path.dirname(f))
        text = open(f, encoding="utf-8").read()

        m = re.match(r'^---\n(.*?)\n---\n?(.*)$', text, re.S)
        if not m:
            print(f"ERRO  {rel}: frontmatter YAML ausente ou mal delimitado")
            errors += 1
            continue
        fm_raw, body = m.group(1), m.group(2)
        try:
            fm = yaml.safe_load(fm_raw)
        except yaml.YAMLError as e:
            print(f"ERRO  {rel}: YAML inválido: {e}")
            errors += 1
            continue

        problems, warns = [], []

        name = fm.get("name", "")
        if not name:
            problems.append("campo 'name' ausente")
        else:
            if not NAME_RE.match(name):
                problems.append(f"'name' inválido: {name!r} (use minúsculas [a-z0-9._-])")
            if name != dirname:
                problems.append(f"'name' ({name}) difere do nome da pasta ({dirname})")

        desc = fm.get("description", "")
        if not desc:
            problems.append("campo 'description' ausente")
        elif len(desc) > 200:
            warns.append(f"description longa ({len(desc)} chars; ideal <=60)")

        tags = (((fm.get("metadata") or {}).get("hermes") or {}).get("tags"))
        if not tags:
            warns.append("metadata.hermes.tags ausente ou vazio")

        for sec in REQUIRED_SECTIONS:
            if re.search(r'^#+\s*' + re.escape(sec), body, re.I | re.M) is None:
                warns.append(f"seção recomendada ausente: '{sec}'")

        if body.count("```") % 2 != 0:
            problems.append("blocos de código com cercas ``` desbalanceadas")

        status = "OK  " if not problems else "ERRO"
        print(f"{status}  {rel}  (name={name or '?'}, tags={tags or '-'})")
        for p in problems:
            print(f"       ✗ {p}"); errors += 1
        for w in warns:
            print(f"       ! {w}"); warnings += 1

    print(f"\nResumo: {len(files)} skills · {errors} erro(s) · {warnings} aviso(s)")
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main())
