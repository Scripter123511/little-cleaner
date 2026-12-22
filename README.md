# little-cleaner

Vind en ruim lege bestanden en mappen op in Termux met een Textual pop-up.

## Functies
- Scant de huidige map en submappen op lege bestanden (0 bytes) en lege mappen
- Slaat verborgen mappen en puntbestanden (zoals `.git`, `.ssh`, `.config`, `.cache`) veilig over
- Pop-up met keuze uit **Ja**, **Nee** en **Bekijk**
- Na **Bekijk** wordt het scherm geleegd (`clear`), zie je alle paden en kies je met `lc -y` of `lc -n`

## Installatie & Gebruik
```bash
pip install "git+https://github.com/Scripter123511/little-cleaner.git"
lc start
```

Na **Bekijk**:
```bash
lc -y   # gevonden lege bestanden en mappen wissen
lc -n   # annuleren
```
deels is ai (ik heb alles gecodeerd maar ai vertelde mij hoe ik de fouten fix, niks is overgetypt)
bro waarom is gemini hydrogen 4 er zo juist achter gekomen💀