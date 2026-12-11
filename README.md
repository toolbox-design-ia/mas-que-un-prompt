[Español](README.md) · [English](README.en.md) · [Français](README.fr.md)

# Más que un prompt — Material del libro

Repositorio complementario de **«Más que un prompt»** (Henry Ramírez Reyes, serie INTELIGENCIA ARTIFICIAL, Toolbox Design).

Descargarlo con `git clone` es práctica real del capítulo 7:

```bash
git clone https://github.com/toolbox-design-ia/mas-que-un-prompt.git
```

## Qué contiene

```text
chapters/
  07_git/      .gitignore de ejemplo del capítulo 7
  10_brief/    plantilla de encargo y encargo de ejemplo del capítulo 10
projects/
  17_personal_automation/   automatismo personal: ordena PDF según reglas (capítulo 17)
  18_data_tool/             csv-report: totales de gastos y resumen con la API de un modelo (capítulo 18)
  19_local_app/             libreta de notas en el navegador, con Docker Compose (capítulo 19)
.github/workflows/tests.yml  ejecuta las pruebas de los tres proyectos en cada envío
```

Cada proyecto tiene su `README.md`, `requirements.txt` con rangos de versiones, `requirements.lock` con las versiones exactas y sus pruebas en `tests/`. Para probar uno, desde su carpeta y con Python 3.13 o posterior:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.lock
python -m pytest
```

En `19_local_app`, pytest no va en `requirements.lock`, para que no entre en la imagen Docker: allí se instala `requirements-dev.lock`.

Las pruebas no usan la red: la llamada al modelo de `csv-report` se sustituye por un doble de prueba, así que no hace falta clave de API.

Los fragmentos cortos del libro, como las órdenes de terminal, solo están impresos en el texto. Aquí están los archivos que el libro cita y los proyectos completos.

## Un repositorio, tres ediciones

Las ediciones en español, inglés y francés del libro comparten este repositorio. El código es único, con identificadores y comentarios en inglés, y cada edición imprime los fragmentos con los comentarios traducidos.

## Licencia

MIT para el código. El texto del libro tiene todos los derechos reservados.
