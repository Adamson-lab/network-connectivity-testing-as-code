$ErrorActionPreference = "Stop"
$env:PYTHONPATH = "$PWD\src"
python -m nettestctl.cli validate
python -m nettestctl.cli run
python -m nettestctl.cli compile
python scripts\doctor.py
python -m unittest discover -s tests -p "test_*.py" -v
