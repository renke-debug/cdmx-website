# Analyse: WhatsApp-forecasts naast golfdata

Eerste prototype (12/12/2026). Alle scripts krijgen een werkmap als argument; de data zelf (WhatsApp-export, labels) staat **niet** in de repo (privacy).

| script | wat |
|---|---|
| `parse.py <_chat.txt> <msgs.json>` | WhatsApp-export → berichten |
| `labels.py <werkmap>` | per dag: oordeel van surfweer.nl voor BE (go/nee) + stemming in de groep |
| `model.py <werkmap>` | uurdata Open-Meteo (golf + wind, Blankenberge) → dagkenmerken, koppelen aan labels, model trainen |
| `forecast.py <werkmap>` | go-kans voor de komende 7 dagen |

## Resultaat eerste run

- 623 gelabelde dagen met golfdata (okt 2021 – dec 2026), 58% go.
- Model (gradient boosting): 67% juist tegenover 58% basislijn, AUC 0,74. Bruikbaar signaal, nog geen betrouwbare voorspeller.
- Sterkste factoren: golfperiode > 5 s, golfhoogte > 0,5 m, swell uit NW–N (69% go) tegenover Z–ZW (26% go).
- Goede dagen volgens de groep: langere periode (6,2 s tegenover 5,3 s) en minder wind (15 tegenover 21 km/u).

## Beperkingen

- Labels komen uit trefwoorden, niet uit echt lezen → ruis. Een LLM-extractie is de eerstvolgende verbetering.
- Golfdata is een model (Open-Meteo), geen boeimeting. Meetnet Vlaamse Banken vraagt een account.
- Enkel dagen waarop BE vermeld werd zijn gelabeld (selectie-effect).
- Nog geen getij en geen uurvensters.
