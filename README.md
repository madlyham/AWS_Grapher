# aws-grapher

An AI-agent skill (and a plain checklist for people) for drawing **AWS architecture diagrams in draw.io** to one house standard.

| Part | What it is |
| --- | --- |
| [SKILL.md](SKILL.md) | Steps an AI agent follows (Antigravity / Claude Code / Gemini CLI skill format) |
| [references/standard.md](references/standard.md) | The full standard: icons, colours, grid, labels, lines, XML rules, checklist |
| [templates/aws-style-template.drawio](templates/aws-style-template.drawio) | Sample diagram (ReLoop). Copy it, then edit |
| [scripts/validate_drawio.py](scripts/validate_drawio.py) | Checks a `.drawio` file against the hard rules |
| [scripts/focus_view.py](scripts/focus_view.py) | Makes a copy with everything faded except the chosen parts |

## Install for an agent

Clone into your skills folder, for example:

```
git clone https://github.com/madlyham/aws-grapher.git ~/.agents/skills/aws-grapher
```

## Use by hand

Needs Python 3.8+ only (no extra packages).

```
python -B scripts/validate_drawio.py my-diagram.drawio
python -B scripts/focus_view.py full.drawio part.drawio lambda apigw
```

`validate_drawio.py` prints `OK`, or one line per problem, and exits 0 / 1, so it also works in CI.

Export PNG (200 %, border 20) with [draw.io desktop](https://github.com/jgraph/drawio-desktop/releases):

```
draw.io -x -f png -s 2 -b 20 -o out.png in.drawio
```

## Tests

```
python -B -m unittest discover -s tests -v
```

## Note

Publish only the placeholder account id `123456789012`. The validator rejects any other 12-digit number.
