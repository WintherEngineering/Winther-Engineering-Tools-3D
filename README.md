# Winther Engineering Tools

A small Python toolkit for makers. Generate a hollow cylindrical spacer, convert slicer filament length to material cost, or estimate water flow for a heat load.

## Quick start

Extract all files and open a terminal in this directory. Use Python 3.10 or later. No dependencies or network access required. On Windows you can replace python3 with py.

```sh
python3 winther.py spacer 20 6.5 10 sample.3mf
python3 winther.py spacer 20 6.5 10 sample.stl
python3 winther.py filament 10 1.75 1.27 160
python3 winther.py water 10 5
python3 -m unittest -v
```

- **spacer** takes outer diameter, bore diameter and height in mm, then a new output filename. The included spacer.3mf and spacer.stl show the same 20 × 6.5 × 10 mm example. Import one as geometry in a slicer, center it on the plate and select your printer and material. Check the first layer and hole size before printing. There is no printer profile or clearance compensation. The generator checks signed volume and edge orientation before export. It does not inspect third-party files.
- **filament** takes length in metres, diameter in mm, density in g/cm³ and price in DKK/kg. Use total length from your slicer and density from the filament manufacturer. The example gives 30.55 g and 4.89 DKK. Excludes electricity and machine costs.
- **water** takes net heat transfer in kW and positive temperature difference in K. The example gives 28.71 L/min. Assumes steady flow, water density 1 kg/L and specific heat 4.18 kJ/(kg K). This approximation excludes pressure losses, temperature-dependent properties and additives. It cannot size a pump.

## Dansk vejledning

Åbn spacer.3mf i Bambu Studio som geometri, vælg din A1, dyse og dit filament, og centrér modellen. Bøsningen er 20 mm udvendigt med et hul på 6,5 mm og en højde på 10 mm. Kontrollér målene i forhåndsvisningen. Prøveprint før brug, da hullet kan blive mindre ved print.

Kør kommandoerne ovenfor fra den udpakkede mappe for at ændre mål eller beregne forbrug. Brug punktum til decimaler og et nyt filnavn hver gang. Filamentberegningen bruger antal meter fra sliceren, trådens diameter, massefylde og kilopris. Vandberegningen giver et overslag i liter pr. minut ud fra varmeeffekt og temperaturforskel.

## Contributing

Please include input values, expected results, and a reproducible test in bug reports or pull requests. Avoid confidential models and production data.

MIT license. See LICENSE.
