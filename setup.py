from setuptools import setup, find_packages

setup(
    name='galex_pipeline',
    version='0.4.0',
    packages=find_packages(),
    py_modules=['galex_pipeline_class'],
    python_requires='>=3.9',
    install_requires=['astropy', 'numpy', 'matplotlib', 'reproject', 'astroquery', 'pandas'],
    description='GALEX download, image screening, cropping and stacking',
    author='Akhil Krishna R',
    url='https://github.com/akhilkrishnar0/galex-pipeline',
)
