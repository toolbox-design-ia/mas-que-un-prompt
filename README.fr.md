[Español](README.md) · [English](README.en.md) · [Français](README.fr.md)

# Plus qu'un prompt — Matériel du livre

Dépôt complémentaire de **« Más que un prompt »** (Henry Ramírez Reyes, Toolbox Design).

Le télécharger avec `git clone` est une pratique réelle du chapitre 7 :

```bash
git clone https://github.com/toolbox-design-ia/mas-que-un-prompt.git
```

## Contenu

```text
chapters/
  07_git/      .gitignore d'exemple du chapitre 7
  10_brief/    modèle de commande et commande d'exemple du chapitre 10
projects/
  17_personal_automation/   automatisation personnelle : range des PDF selon des règles (chapitre 17)
  18_data_tool/             csv-report : totaux de dépenses et résumé par l'API d'un modèle (chapitre 18)
  19_local_app/             carnet de notes dans le navigateur, avec Docker Compose (chapitre 19)
.github/workflows/tests.yml  lance les tests des trois projets à chaque envoi
```

Chaque projet a son `README.md`, un `requirements.txt` avec des plages de versions, un `requirements.lock` avec les versions exactes et ses tests dans `tests/`. Pour en tester un, depuis son dossier et avec Python 3.13 ou ultérieur :

```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell : .venv\Scripts\Activate.ps1
python -m pip install -r requirements.lock
python -m pytest
```

Dans `19_local_app`, pytest n'est pas dans `requirements.lock`, pour qu'il reste hors de l'image Docker : installez-y `requirements-dev.lock`.

Les tests n'utilisent pas le réseau : un double de test remplace l'appel au modèle dans `csv-report`, donc aucune clé d'API n'est nécessaire.

Les fragments courts du livre, comme les commandes du terminal, sont seulement imprimés dans le texte. Ce dépôt contient les fichiers que le livre cite et les projets complets.

## Un dépôt, trois éditions

Les éditions espagnole, anglaise et française du livre partagent ce dépôt. Le code est unique, avec des identifiants et des commentaires en anglais, et chaque édition imprime les fragments avec les commentaires traduits.

## Licence

MIT pour le code. Le texte du livre : tous droits réservés.
