"""Дозволяє запускати пакет як python -m mazeart."""
import sys

from mazeart.cli import main

sys.exit(main())