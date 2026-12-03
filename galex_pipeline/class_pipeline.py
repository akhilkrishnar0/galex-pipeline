"""Notebook-facing GALEX processing without rrhr dependency."""
from pathlib import Path
from astropy import units as u
from astropy.io import fits
from .download import download_galex
from .pipeline import process_galaxy
from .plotter import plot_fuv_nuv
from .io_utils import image_pairs
from .image_check import run_check
from astropy.coordinates import SkyCoord

class GalexPipeline:
    def __init__(self, base_dir="downloaded_galex", plot_dir="galex_plots", retries=3):
        self.base_dir = Path(base_dir).resolve()
        self.plot_dir = Path(plot_dir).resolve()
        self.retries = retries
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.plot_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def clean_name(g):
        return g.replace(" ", "")

    def is_done(self, galaxy):
        folder = self.base_dir / self.clean_name(galaxy) / "cropped"
        for band in ("FUV", "NUV"):
            for suffix in ("stacked", "coverage"):
                path = folder / f"{band}_{suffix}.fits"
                if not path.is_file() or fits.getheader(path).get("WGHTTYPE") != "UNIFORM":
                    return False
        return True

    def already_downloaded(self, galaxy):
        folder = self.base_dir / self.clean_name(galaxy)
        return all(image_pairs(folder, band) for band in ("FUV", "NUV"))

    def download_galex(self, galaxy, size=0.1*u.deg, unzip=True):
        if not unzip:
            raise ValueError("This pipeline requires extracted FITS images")
        return download_galex(galaxy, root=self.base_dir, radius=size, retries=self.retries)

    def run_download(self, galaxy):
        return self.download_galex(galaxy)

    def check_images(self, galaxies, config=None, output_dir="galex_image_check_results", make_pdfs=True):
        catalog = []
        for galaxy in galaxies:
            pos = SkyCoord.from_name(galaxy)
            catalog.append(dict(galaxy=self.clean_name(galaxy), ra_deg=pos.ra.deg, dec_deg=pos.dec.deg))
        return run_check(catalog, self.base_dir, output_dir, config, make_pdfs)

    def process(self, galaxy, crop_size=300, check_config=None, exclude=None, make_pdfs=True):
        return process_galaxy(galaxy, root=self.base_dir, crop_size=crop_size,
                              check_config=check_config, exclude=exclude, make_pdfs=make_pdfs)

    def plot(self, galaxy):
        return plot_fuv_nuv(galaxy, self.base_dir, self.plot_dir)

    def run(self, galaxies, crop_size=300, skip_download=True,
            skip_process=False, skip_plot=False, check_config=None, exclude=None, make_pdfs=True):
        results = {}
        for galaxy in galaxies:
            result = {}
            if not skip_download:
                result["download"] = self.run_download(galaxy)
            if not skip_process:
                result["process"] = self.process(galaxy, crop_size, check_config,
                    (exclude or {}).get(self.clean_name(galaxy), []), make_pdfs)
            if not skip_plot:
                result["plot"] = self.plot(galaxy)
            results[galaxy] = result
        return results
