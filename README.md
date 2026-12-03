# GALEX Pipeline

Download, inspect, crop and stack GALEX FUV/NUV observations.

## Installation

```bash
git clone https://github.com/akhilkrishnar0/galex-pipeline.git
cd galex-pipeline
pip install -e .
```

For existing installations: `git pull --ff-only && pip install -e .`.
Restart the notebook kernel.

## Example: download, check and stack

```python
from galex_pipeline import GalexPipeline, CheckConfig, build_exclusions
from astropy import units as u

pipe = GalexPipeline()
galaxies = ["UGC9024"]
config = CheckConfig(radius_arcmin=2.5, min_coverage=0.95)

for galaxy in galaxies:
    pipe.download_galex(galaxy)

# Inspect good and rejected observations in the PDF reports.
table = pipe.check_images(galaxies, config=config)
exclude = build_exclusions(table)

# Optional: add visually rejected intensity filenames.
# exclude["UGC9024"].append("actual-observation-fd-int.fits")

pipe.run(galaxies, crop_size=800*u.arcsec,
         skip_download=True, check_config=config, exclude=exclude)
```

Image checking also runs automatically before every stack. Only OK images
not manually excluded are cropped and stacked. Raw FITS files are preserved.
If either band has no accepted images, processing raises an error.
Old outputs may remain after a failed run; do not use them as new results.

## Outputs

- `galex_image_check_results/`: good/invalid PDFs, coverage CSV and exclusions JSON.
- `downloaded_galex/<galaxy>/image_check/`: per-galaxy screening and final stack selection.
- `downloaded_galex/<galaxy>/cropped/`: FUV/NUV stacked FITS and coverage maps.
- `galex_plots/`: combined FUV/NUV plots.

## Notes

- Screening uses finite, nonzero intensity pixels within a circular aperture
  (default radius 2.5 arcmin and minimum coverage 99%; adjustable).
  This is not a response-map or artifact-mask measurement. Review the PDFs,
  and increase the radius as needed for extended galaxies.
- The stack is a reprojected **uniform-weight mean**, not exposure-weighted.
  No rrhr maps are required. Uncovered pixels are NaN; coverage counts contributing images.
- Integer crop sizes are pixels; angular quantities specify angular size.
- Review archive observations for duplicate photon content (coadds and their visits).
- Image checking does not replace background subtraction, uncertainty estimation,
  or photometric calibration.

Image screening adapted from [galex-image-check](https://github.com/akhilkrishnar0/galex-image-check).
