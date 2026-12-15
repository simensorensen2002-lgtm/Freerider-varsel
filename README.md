# Freerider-varsel: Kristiansand → Oslo

Sjekker Hertz Freerider hvert 10. minutt og sender push til iPhonen når en gratis bil fra Kristiansand (inkl. Kjevik) til Oslo (inkl. Gardermoen) dukker opp. Gratis, kjører i skyen.

## Oppsett (ca. 10 min)

1. **ntfy på iPhone**: Last ned «ntfy» fra App Store. Trykk + og abonner på et emne bare du vet om, f.eks. `simen-freerider-8k3j2`.
2. **GitHub**: Lag en konto på github.com hvis du ikke har en. Lag et nytt **offentlig** repo (offentlig = ubegrenset gratis kjøretid).
3. **Last opp filene**: «Add file» → «Upload files», og dra inn alt fra denne mappen, også mappen `.github`. (Finder skjuler den: trykk Cmd+Shift+. for å vise den.)
4. **Legg inn emnet som hemmelighet**: Settings → Secrets and variables → Actions → «New repository secret». Navn: `NTFY_TOPIC`, verdi: emnet fra steg 1.
5. **Test**: Actions-fanen → «Freerider-varsel» → «Run workflow» → huk av «test» → Run. Du skal få en varsling på mobilen.

Ferdig. Den kjører nå av seg selv.

## Endre rute
Legg til repo-variabler eller rediger standardverdiene `FROM_WORDS` og `TO_WORDS` i skriptet (kommaseparerte ord som stedsnavnet må inneholde).

## Greit å vite
- GitHub kan forsinke planlagte kjøringer med noen minutter.
- Er repoet uten aktivitet i 60 dager, slår GitHub av planen. Skriptet lagrer `seen.json` når det finner biler, noe som teller som aktivitet, men sjekk Actions-fanen av og til.
- Varselet lenker til hertzfreerider.no der du booker selv.
