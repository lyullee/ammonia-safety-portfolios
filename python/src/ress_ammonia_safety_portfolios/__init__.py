"""Read the versioned public supplement for the RESS ammonia supply study."""
import csv
from importlib.resources import files as resource_files
from io import BytesIO, StringIO
from zipfile import ZipFile

__version__ = "1.1.0"


def _archive():
    """Open the packaged, immutable data ZIP."""
    return ZipFile(BytesIO(resource_files(__package__).joinpath("supplement.zip").read_bytes()))


def files():
    """Return the paths included in this release."""
    with _archive() as zipped:
        return tuple(zipped.namelist())


def asset(name):
    """Read a named file as bytes."""
    with _archive() as zipped:
        return zipped.read(name)


def read_table(name):
    """Read an included CSV as a list of dictionaries using the published header."""
    if not name.endswith(".csv"):
        raise ValueError("Select a CSV file from files().")
    return list(csv.DictReader(StringIO(asset(name).decode("utf-8-sig"))))
