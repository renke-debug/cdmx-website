# Surfapp België: plan

Focus: Oostende → Heist, met Blankenberge als thuisbasis.
Doel: elke dag een duidelijk antwoord op "gaan we vandaag, waar en wanneer?", afgestemd op de Belgische kust in plaats van op Holland.

---

## 1. Waarom dit werkt (strategie)

- **Het gat in de markt:** de betalende WhatsApp is goed maar NL-gericht. België krijgt één zin ("go voor de zuiderburen"), zonder spotdetail tussen Oostende en Heist.
- **Wat ons onderscheidt:** wij combineren *echte metingen* (boeien van Meetnet Vlaamse Banken) met *voorspellingen* en *onze eigen sessies*. Generieke apps (Surfline, Windy, MSW) doen enkel het tweede.
- **De echte troef is data die niemand anders heeft:** onze eigen logboek-ratings per spot + de archief-WhatsApp-berichten. Daarmee leert de app wat "goed" betekent voor *onze* spots.

**Belangrijkste les meteen:** begin zo snel mogelijk met data verzamelen. Boeimetingen kun je achteraf opvragen, maar de voorspelling *zoals die toen was* niet altijd. Elke dag wachten is een dag minder trainingsdata.

---

## 2. Spots (v1)

| spot | opmerking |
|---|---|
| Oostende – oosterstaketsel / staketsel | referentiespot, dicht bij boei-data |
| Bredene / De Haan | open strand, golfbrekers |
| Wenduine | |
| Blankenberge (pier / havengeul) | thuisspot, meeste eigen data |
| Zeebrugge (oostkant) | beschut tegen W-swell door de havendam |
| Knokke-Heist | |

Per spot vastleggen: oriëntatie van de kust (± NNW-gericht), welke windrichting offshore is (grofweg ZO–Z–ZW), welk getij werkt, welke swellrichting binnenkomt.

---

## 3. Databronnen

| bron | wat | rol | status |
|---|---|---|---|
| **Meetnet Vlaamse Banken** (API, gratis account) | golfhoogte, periode, wind, watertemp, waterstand per meetpaal | *de waarheid*: wat er écht liep | te verifiëren: stationcodes A2-boei, Oostende oosterstaketsel, Bol van Heist, Wandelaar |
| **MUMM / KBIN ODNature** (forecast Oostende) | golfhoogte-voorspelling Belgisch model | Belgische forecast | te verifiëren: ruwe data (NetCDF/THREDDS) of enkel grafieken? |
| **Open-Meteo Marine + Forecast API** | swell, periode, richting, wind per coördinaat, ook historische forecasts | forecast per spot, gratis, makkelijk | klaar voor gebruik |
| **Getijden** (Meetnet / MDK getijtabellen) | hoog- en laagwater | getij is cruciaal aan onze kust | te verifiëren |
| **WhatsApp-groep** (export .txt) | expertvoorspellingen, vooral NL | labels + benchmark | export via pc |
| **Eigen logboek** (nieuw) | wie, waar, wanneer, rating 1–5, board | de belangrijkste dataset | te bouwen |
| **Webcams** (strand) | snapshots elke 15–30 min → AI-score, aantal surfers, clean/choppy; later timestack voor golfperiode | *stranddata*: wat er echt aan de kant breekt, automatische rating | lijst cams + rechten te bevestigen |

### Webcams als stranddata

- **Surfers tellen** in het water is de beste automatische maatstaf ("als er gesurft wordt, liep er iets").
- **AI-beoordeling per beeld:** flat / klein / surfbaar / goed + clean of choppy.
- **Koppelen** aan de boei en de forecast van hetzelfde uur → kalibratie per spot (boei offshore ≠ strand).
- **Timestack** (fase 2, enkel bij een vaste camera): golfperiode en sets meten uit video.
- **Valkuilen:** rechten bij het tonen in de app, mist/regen/donker filteren, verschuivende camera's.

---

## 4. Hoe we de WhatsApp-berichten gebruiken

1. Chat exporteren (zonder media) → `.txt`.
2. Een LLM zet elk bericht om naar gestructureerde data:
   `datum, dag, regio/spot, tijdvenster, verwachte hoogte, wind, oordeel (go/maybe/flat)`.
   Voorbeeld van het bericht van vandaag:
   `donderdag | BE kust | 12:45–14:30 best | heuphoog | offshore, weinig wind | GO`
3. Die voorspellingen naast de **gemeten** boeidata van die dag leggen → hoe vaak klopte het voor België?
4. Patronen eruit halen: welke combinaties (bv. *ONO-wind bouwt swell op → draait naar O/ZO = clean*) leveren voor België een go op?

**Eerste analyse van de export (29/11/2026):**
- ±22.800 berichten (2020–2026), waarvan ±1.145 forecasts van surfweer.nl.
- ±2.700 zinnen die over België gaan (BE, Oostende, Knokke …), ±700 met een go-signaal → veel meer BE-data dan verwacht.
- **Bonus:** ±20.000 berichten van de groep zelf zijn een *gratis historisch logboek* ("twas nice", "flat", "clean as hell"). Staketsel wordt ±365 keer genoemd, de pier ±124, Wenduine ±63 en Heist ±75.
- Volgende stap: elk bericht met een LLM per dag omzetten naar gestructureerde data (forecast BE + oordeel van de groep), daarna koppelen aan de historische boeidata van Meetnet.
- De ruwe export bevat telefoonnummers en namen: **nooit in een publieke repo zetten.**

Let op: de berichten blijven privé-input. Niet doorpubliceren in de app (betaalde content).

---

## 5. Het scoremodel (in stappen)

**Stap A – regels (meteen bruikbaar)**
Score per spot per uur op basis van:
- golfhoogte + periode (min. drempel, bv. > 0,5 m en > 5 s)
- windrichting t.o.v. de kust (offshore = bonus, onshore = straf) en windkracht
- getij-venster per spot
- swellrichting (NO–N–NW komt binnen; W-swell wordt deels afgeschermd)

**Stap B – kalibreren**
Gewichten bijstellen met het eigen logboek + WhatsApp-labels + boeimetingen.

**Stap C – leren (pas na ± 6–12 maanden data)**
Eenvoudig model (bv. gradient boosting) dat voorspelt: "rating ≥ 3 morgen om 14u in Blankenberge?". Niet eerder: met te weinig data overfit je gegarandeerd.

---

## 6. Productvorm

**v1 = PWA (webapp die je op je startscherm zet)**, geen App Store.
- Snel te bouwen, gratis te hosten, werkt op iPhone en Android.
- Push-notificaties: "Go-alert: Blankenberge morgen 13–15u, heuphoog offshore".

Schermen:
1. **Vandaag/morgen** – per spot een kleur (rood/oranje/groen) + beste tijdvenster.
2. **Live** – huidige boeidata (golf, wind, getij, watertemp).
3. **Logboek** – sessie invoeren in 15 seconden.
4. **Forecast vs. realiteit** – hoe goed klopten we vorige week.

---

## 7. Technische architectuur (licht en goedkoop)

```
[cron, elk uur]  Python-collector (GitHub Actions)
      │  Meetnet API · Open-Meteo · MUMM · getij
      ▼
[database]  Supabase (Postgres, gratis tier)
      │  tabellen: observations, forecasts, tides, spots, sessions, whatsapp_msgs
      ▼
[scoring]  Python-functie → scores per spot per uur
      ▼
[frontend]  PWA (statisch, bv. Vite + Supabase client) + web push
```

Aanbeveling: **een aparte repo** voor de surfapp, los van deze website.

---

## 8. Roadmap

| fase | wat | duur |
|---|---|---|
| **0. Verkenning** | Meetnet-account, stationcodes checken, MUMM-data testen, WhatsApp exporteren | week 1 |
| **1. Data verzamelen** | collector live, alles elk uur opslaan | week 2 (en dan permanent laten lopen) |
| **2. WhatsApp-analyse** | berichten parsen, naast metingen leggen, eerste inzichten | week 2–3 |
| **3. Regelmodel + simpele app** | score per spot, vandaag/morgen-scherm, logboek | week 3–5 |
| **4. Alerts** | push bij "go" voor Blankenberge e.o. | week 6 |
| **5. Kalibratie** | gewichten bijstellen met logboek | doorlopend |
| **6. ML-model** | als er genoeg data is | na 6–12 maanden |

---

## 9. Valkuilen

- **Boei ≠ strand.** De A2-boei meet offshore; aan de kant is het kleiner en de zandbanken spelen mee. Kalibreren per spot is nodig.
- **Getij wordt onderschat.** Met ± 4–5 m verschil kan een spot binnen een uur aan- of uitgaan.
- **Te vroeg ML.** Een handvol goede dagen per maand is weinig data. Eerst regels.
- **Logboek dat niemand invult.** Maak het extreem snel (3 tikken) en maak het sociaal (wie was er, foto).
- **Gebruiksvoorwaarden.** Meetnet- en MUMM-data: voorwaarden checken, zeker bij publiek gebruik. WhatsApp-content niet republiceren.
- **Scrapen van grafieken** is fragiel. Liever officiële data-endpoints.

---

## 10. Volgende stappen (concreet)

1. [ ] Account aanmaken op Meetnet Vlaamse Banken (API-toegang).
2. [ ] WhatsApp-groep exporteren op pc (zonder media) → `.txt` delen.
3. [ ] Spotlijst bevestigen + per spot: beste getij en windrichting (eigen kennis).
4. [ ] Beslissen: aparte repo + Supabase-account.
5. [ ] Collector bouwen en live zetten, zodat de data vanaf nu binnenloopt.
