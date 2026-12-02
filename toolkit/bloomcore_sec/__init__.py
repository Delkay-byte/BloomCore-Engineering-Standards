"""BloomCore Security Testing and Assurance Toolkit.

Zero third-party runtime dependencies: standard library only, so the toolkit can
run on a locked-down assessment workstation without installing packages.

Public surface is intentionally small. Import submodules directly:

    from bloomcore_sec import scope, preflight, findings, report
"""

__version__ = "1.1.1"
TOOLKIT_SCHEMA = "bloomcore-toolkit/v1"
SCOPE_SCHEMA = "bloomcore-scope/v1"
FINDING_SCHEMA = "bloomcore-finding/v1"
