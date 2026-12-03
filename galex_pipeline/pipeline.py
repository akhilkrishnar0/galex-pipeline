"""Screen, crop and stack GALEX intensity images."""
from pathlib import Path
from astropy.coordinates import SkyCoord
from astropy import units as u
from .io_utils import unzip_galex_files, organize_fits, image_pairs
from .crop import crop_band
from .stack import stack_band
from .image_check import run_check

def process_galaxy(gname, root="downloaded_galex", crop_size=800*u.arcsec,
                   check_config=None, exclude=None, make_pdfs=True):
    name = gname.replace(" ", "")
    folder = Path(root) / name
    if not folder.is_dir():
        raise FileNotFoundError(f"Download data first: {folder}")
    pos = SkyCoord.from_name(gname)
    unzip_galex_files(folder)
    organize_fits(folder)
    table = run_check([dict(galaxy=name, ra_deg=pos.ra.deg, dec_deg=pos.dec.deg)],
                      base_dir=root, output_dir=folder/"image_check",
                      config=check_config, make_pdfs=make_pdfs)
    manual = set(exclude or [])
    known = {Path(p).name for p in table.file}
    if manual - known:
        raise ValueError(f"Unknown exclusions: {sorted(manual-known)}")
    selected = {}
    for band in ("FUV", "NUV"):
        good = table[(table.band == band) & (table.status == "OK")]
        selected[band] = [Path(p) for p in good.file if Path(p).name not in manual]
        if not selected[band]:
            raise ValueError(f"No accepted {band} images for {gname}; see {folder/'image_check'}")
    table["selected"] = [(r.status == "OK" and Path(r.file).name not in manual)
                         for r in table.itertuples()]
    table.to_csv(folder/"image_check"/"stack_selection.csv", index=False)
    crops = {}
    for band, inputs in selected.items():
        crops[band] = crop_band(folder, band, pos.ra.deg, pos.dec.deg, crop_size, inputs=inputs)
        if not crops[band]:
            raise ValueError(f"No overlapping {band} images for {gname}")
    return {band: stack_band(folder/"cropped", band, pairs=paths)
            for band, paths in crops.items()}

def process_many(galaxy_list, root="downloaded_galex", crop_size=800*u.arcsec,
                 check_config=None, exclude=None, make_pdfs=True):
    return {g: process_galaxy(g, root, crop_size, check_config,
                              (exclude or {}).get(g.replace(" ", ""), []), make_pdfs)
            for g in galaxy_list}
