"""Typed errors so the CLI can return meaningful exit codes.

Exit codes are part of the toolkit contract:

    0  success / no gating findings
    1  findings exceeded the configured gate
    2  usage or validation error (bad arguments, bad scope record)
    3  safety refusal (scope, profile, environment or approval check failed)
    4  required external tool missing or unusable
    5  internal error
"""


class ToolkitError(Exception):
    """Base class for expected toolkit failures."""

    exit_code = 5


class UsageError(ToolkitError):
    """The caller supplied invalid arguments or a malformed record."""

    exit_code = 2


class SafetyRefusal(ToolkitError):
    """A safety, scope or authorisation control refused the operation.

    This is the error that must never be bypassed by retrying with different
    flags. It always means: stop, read the message, get human authorisation.
    """

    exit_code = 3


class ToolUnavailable(ToolkitError):
    """A required external binary is missing or not runnable."""

    exit_code = 4


class GateFailed(ToolkitError):
    """Findings at or above the gate threshold were present."""

    exit_code = 1
