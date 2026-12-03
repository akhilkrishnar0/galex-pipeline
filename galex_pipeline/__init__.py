from .pipeline import process_galaxy, process_many
from .plotter import plot_fuv_nuv
from .download import download_galex
from .class_pipeline import GalexPipeline

from .image_check import CheckConfig, run_check, build_exclusions

__version__ = "0.4.0"
__all__ = ["process_galaxy", "process_many", "plot_fuv_nuv", "download_galex", "GalexPipeline", "CheckConfig", "run_check", "build_exclusions"]
