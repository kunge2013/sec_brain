"""
sec_brain module entry point - allows python -m sec_brain
"""

from .cli import main

if __name__ == "__main__":
    import sys
    sys.exit(main())
