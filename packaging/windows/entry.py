"""Frozen-app entry point. Keeps the package imports relative to replicator, not to this launcher."""
import sys

# A frozen app may sit under Program Files. Never try to write bytecode next to a bundled helper.
sys.dont_write_bytecode = True

from replicator.app import main

if __name__ == "__main__":
    sys.exit(main())
