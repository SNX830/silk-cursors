<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/banner-dark.png">
  <img src="docs/banner-light.png" alt="Silk: smooth, minimal black cursors for Windows 10 and 11">
</picture>

<p align="center">
  <a href="https://github.com/SNX830/silk-cursors/releases/latest"><img src="https://img.shields.io/github/v/release/SNX830/silk-cursors?style=flat-square&color=1d1d1f&label=release" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-1d1d1f?style=flat-square" alt="Windows 10 and 11">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-1d1d1f?style=flat-square" alt="MIT licence"></a>
</p>

<p align="center">
  <a href="https://github.com/SNX830/silk-cursors/releases/latest/download/Silk.zip"><b>Download</b></a> ·
  <a href="#install">Install</a> ·
  <a href="#build-it-yourself">Build</a> ·
  <a href="#français">Français</a>
</p>

**Silk** is a set of black cursors for Windows that look smooth and quiet. Each cursor is a solid black shape with a thin white outline and a soft shadow. There is no blue halo and nothing over-sized: Silk is the same size as the cursors Windows ships with.

## The cursors

All 17 Windows cursor roles are covered, including the two that Windows 11 added (Location select and Person select).

![All 17 Silk cursors, on a light and a dark background](docs/cursors.png)

**Busy** and **Working in background** are animated:

<img src="docs/animation.gif" alt="Busy and Working in background cursors, animated" width="396">

At actual size on a 100 % display:

<img src="docs/real-size.png" alt="All cursors at their real size, 32 px" width="384">

## Why Silk

- **Same size as stock.** The normal pointer is about 15 × 19 px at 100 %, close to the default Windows arrow.
- **Sharp at any scaling.** Every file holds 32, 48, 64, 96 and 128 px versions. Windows picks the right one for 100 %, 150 %, 200 % and more, so nothing is blurry or stretched.
- **Readable everywhere.** The white outline and the light shadow keep each cursor visible on white pages, dark apps and photos.
- **Drawn from scratch.** Every shape is vector code in this repository. No artwork is taken from macOS or any other product.

## Install

1. [Download **Silk.zip**](https://github.com/SNX830/silk-cursors/releases/latest/download/Silk.zip) and unzip it.
2. In the `Silk` folder, right-click **`install.inf`** and choose **Install**. On Windows 11 it may be under **Show more options**. Windows asks for administrator rights, because the files are copied to `C:\Windows\Cursors\Silk`.
3. Open **Settings › Bluetooth & devices › Mouse › Additional mouse settings**, then the **Pointers** tab.
4. Pick **Silk** in the **Scheme** list and click **Apply**.

> [!NOTE]
> The **Size** slider in *Accessibility › Mouse pointer and touch* does not apply to custom cursors. Silk always keeps the size it was drawn at.

### Uninstall

In the same **Pointers** tab, pick another scheme (for example *Windows Default*) and click **Apply**. To remove Silk from the list, select it and click **Delete**. You can then delete the `C:\Windows\Cursors\Silk` folder.

## Files

| File | Windows role |
|---|---|
| `pointer.cur` | Normal select |
| `help.cur` | Help select |
| `working.ani` | Working in background |
| `busy.ani` | Busy |
| `precision.cur` | Precision select |
| `text.cur` | Text select |
| `handwriting.cur` | Handwriting |
| `unavailable.cur` | Unavailable |
| `vert.cur` / `horz.cur` | Vertical / horizontal resize |
| `dgn1.cur` / `dgn2.cur` | Diagonal resize 1 / 2 |
| `move.cur` | Move |
| `alternate.cur` | Alternate select |
| `link.cur` | Link select |
| `pin.cur` | Location select |
| `person.cur` | Person select |

## Build it yourself

The cursors are drawn as vector shapes on a 32 px grid in [`src/design.py`](src/design.py). The build script renders every size and writes the `.cur` and `.ani` files itself, so no cursor editor is needed.

```powershell
pip install -r requirements.txt
python build.py
```

This rebuilds `dist/Silk/` (the cursor files and `install.inf`) and the images in `docs/`. It needs Python 3.10 or later, [Pillow](https://python-pillow.org/) and [resvg-py](https://pypi.org/project/resvg-py/).

| Path | What it does |
|---|---|
| [`src/design.py`](src/design.py) | The shapes, colours, outline, shadow and hotspots |
| [`src/curfile.py`](src/curfile.py) | Writes `.cur` (multi-size) and `.ani` (animated) files |
| [`src/showcase.py`](src/showcase.py) | Makes the README images |
| [`build.py`](build.py) | Renders everything and writes `install.inf` |

To tweak a cursor, change its shape in `design.py` and run the build again. The thickness of the white outline is `OUT`, and the shadow is set by `SHADOW_BLUR`, `SHADOW_DY` and `SHADOW_OPACITY`.

## Licence

[MIT](LICENSE), for both the code and the cursor artwork. You can use, change and share Silk freely, including in other packs.

---

## Français

**Silk** est un pack de curseurs noirs pour Windows 10 et 11, lisses et sobres. Chaque curseur a un fin contour blanc et une ombre douce, sans halo bleu. Ils ont la même taille que les curseurs Windows d'origine.

- **Les 17 rôles** de Windows sont couverts, y compris « Sélection d'un emplacement » et « Sélection d'une personne ».
- **Nets à toutes les mises à l'échelle** : chaque fichier contient 32, 48, 64, 96 et 128 px. Windows choisit la bonne taille selon ton écran (100 %, 150 %, 200 %…).
- **Animés** pour « Occupé » et « Traitement en arrière-plan ».

### Installer

1. [Télécharge **Silk.zip**](https://github.com/SNX830/silk-cursors/releases/latest/download/Silk.zip) et décompresse-le.
2. Dans le dossier `Silk`, fais un clic droit sur **`install.inf`**, puis **Installer**. Sous Windows 11, l'option est parfois dans *Afficher plus d'options*. Windows demande les droits administrateur pour copier les fichiers dans `C:\Windows\Cursors\Silk`.
3. Ouvre **Paramètres › Bluetooth et appareils › Souris › Paramètres de souris supplémentaires**, onglet **Pointeurs**.
4. Choisis le modèle **Silk**, puis **Appliquer**.

Le curseur **Taille** de *Accessibilité › Pointeur de souris et toucher* ne s'applique pas aux curseurs personnalisés.

**Désinstaller** : dans l'onglet **Pointeurs**, choisis un autre modèle (par exemple *Windows par défaut*), puis **Appliquer**. Pour retirer Silk de la liste, sélectionne-le et clique sur **Supprimer**. Tu peux ensuite supprimer le dossier `C:\Windows\Cursors\Silk`.

### Reconstruire

Les formes sont dans [`src/design.py`](src/design.py). Après une modification, lance :

```powershell
pip install -r requirements.txt
python build.py
```

Licence [MIT](LICENSE).
