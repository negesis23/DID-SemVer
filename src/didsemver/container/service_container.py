from __future__ import annotations

from contextlib import ExitStack
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from didsemver.container.service_container_adopter_mixin import ServiceContainerAdopterMixin
from didsemver.container.service_container_compiler_mixin import ServiceContainerCompilerMixin
from didsemver.container.service_container_load_config_mixin import ServiceContainerLoadConfigMixin
from didsemver.container.service_container_plugins_mixin import ServiceContainerPluginsMixin
from didsemver.container.service_container_scanner_mixin import ServiceContainerScannerMixin
from didsemver.container.service_container_validator_mixin import ServiceContainerValidatorMixin


@dataclass
class ServiceContainer(
    ServiceContainerLoadConfigMixin,
    ServiceContainerScannerMixin,
    ServiceContainerCompilerMixin,
    ServiceContainerValidatorMixin,
    ServiceContainerAdopterMixin,
    ServiceContainerPluginsMixin,
):
    """Lazy DI Context wiring domain ports to concrete infrastructure adapters."""

    project_root: Path
    json_mode: bool = False
    _stack: ExitStack = field(default_factory=ExitStack, init=False, repr=False)

    def __enter__(self) -> ServiceContainer:
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self._stack.close()
