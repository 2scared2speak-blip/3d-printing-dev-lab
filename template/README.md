# Project name

One sentence: what the part does and who needs it.

![Preview](documentation/preview.png)

| Printed size | Material | Time | Filament | Supports |
|---|---|---|---|---|
| 60 x 40 x 25 mm | PLA | 40 min (slicer estimate) | 18 g | none |

## Print it

1. Download the STL from **Releases**.
2. Import it in your slicer, choose the 0.20 mm profile.
3. Check the first layer in the preview, then print.

## Change it

```bash
python -m pip install -r requirements.txt
python scripts/build.py --length 80
python -m pytest
```

## Changes

See the release notes. Tested on: *printer, date, result. Say so if nobody has printed it yet.*
