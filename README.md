# Silk — curseurs pour Windows

Un pack de curseurs noirs pour Windows 10 et 11 : lisses, minimalistes, avec un fin contour blanc et une ombre douce. Ils sont de la même taille que les curseurs Windows d'origine.

![Aperçu des 17 curseurs](docs/preview.png)

- **Les 17 rôles** de Windows 11, y compris « Emplacement » et « Personne ».
- **Nets à toutes les mises à l'échelle** : chaque fichier contient 32, 48, 64, 96 et 128 px. Windows choisit la bonne taille selon ton écran (100 %, 150 %, 200 %…).
- **Animés** pour « Occupé » et « Traitement en arrière-plan ».

<img src="docs/busy.gif" alt="Animation du curseur Occupé" width="80">

## Installer

1. Télécharge le dossier [`dist/Silk`](dist/Silk) (ou le `.zip` de la dernière release).
2. Clic droit sur **`install.inf`**, puis **Installer**. Sous Windows 11, il faut parfois passer par *Afficher plus d'options*. Windows demande l'autorisation administrateur pour copier les fichiers dans `C:\Windows\Cursors\Silk`.
3. Ouvre **Paramètres › Bluetooth et appareils › Souris › Paramètres de souris supplémentaires**, onglet **Pointeurs**. Choisis le modèle **Silk**, puis **Appliquer**.

Pour revenir en arrière, choisis un autre modèle au même endroit, par exemple *Windows par défaut*.

> Le réglage **Taille** de *Accessibilité › Pointeur de souris* ne s'applique pas aux curseurs personnalisés. La taille est celle dessinée dans le pack.

## Modifier et reconstruire

Les curseurs sont dessinés en vectoriel dans [`src/design.py`](src/design.py), sur une grille de 32 px. Le script les rend à toutes les tailles et écrit les fichiers `.cur` / `.ani`.

```powershell
pip install -r requirements.txt
python build.py
```

| Fichier | Rôle Windows |
|---|---|
| `pointer.cur` | Sélection normale |
| `help.cur` | Aide à la sélection |
| `working.ani` | Traitement en arrière-plan |
| `busy.ani` | Occupé |
| `precision.cur` | Précision de la sélection |
| `text.cur` | Sélection de texte |
| `handwriting.cur` | Stylet |
| `unavailable.cur` | Non disponible |
| `vert.cur` / `horz.cur` | Redimensionnement vertical / horizontal |
| `dgn1.cur` / `dgn2.cur` | Redimensionnement diagonal 1 / 2 |
| `move.cur` | Déplacer |
| `alternate.cur` | Autre sélection |
| `link.cur` | Sélection de lien |
| `pin.cur` | Sélection d'un emplacement |
| `person.cur` | Sélection d'une personne |

---

## English

**Silk** is a smooth, minimal black cursor set for Windows 10/11: a thin white outline, a soft shadow, and the same size as the stock cursors. It covers all 17 roles, with 32–128 px in every file so it stays sharp at any display scaling.

**Install:** right-click `dist/Silk/install.inf` › *Install*, then *Mouse settings › Additional mouse settings › Pointers*, pick **Silk** › *Apply*.
**Build:** `pip install -r requirements.txt` then `python build.py`.

## Licence

[MIT](LICENSE), for the code and for the cursor artwork.
