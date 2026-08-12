# APP RECONCILIATION V4 FINALE — PayMeTrust

## Design final
- Image de fond (`assets/fond.jpg`)
- **Dégradé sombre** par-dessus pour la lisibilité
- Textes clairs (`#F5F9FF` / `#C5DCFF`) sur le fond
- Tableaux, métriques et graphiques sur fond blanc semi-opaque
- Logo PayMeTrust (header + sidebar)
- Palette logo `#3070F0`

## Fonctionnel
- **Sélection du type de réconciliation** (Payin / Payout) — plus de dépendance au nom de fichier
- **Sélection du partenaire** via liste déroulante dynamique
- Période date début / fin
- SUCCESS absents filtrés sur la plage
- Nom rapport : `{date_du_jour}_{partenaire}_{date_début}_{date_fin}.xlsx`
- Téléchargement sans rechargement spinner

## Architecture partenaires
Le registre central se trouve dans `partenaires/__init__.py` (`PROCESSORS`).

Pour ajouter un partenaire :
1. Créer le module processeur (ex. `partenaires/monpartenaire_payin.py`)
2. L'importer dans `partenaires/__init__.py`
3. L'ajouter dans le dictionnaire `PROCESSORS` sous le type concerné

## Lancement
```bash
cd "PAYMETRUST APP RECO V4 FINALE"
pip install -r requirements.txt
streamlit run main.py
```
