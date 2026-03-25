"""Component registry for dynamic pipeline assembly."""

from typing import Any

from pipeline.core.exceptions import RegistryError


class ComponentRegistry:
    """Registry for pipeline components (extractors, transformers, loaders).

    Components are registered by name and retrieved on demand, enabling
    config-driven pipeline construction without hardcoded imports.
    """

    def __init__(self) -> None:
        self._registry: dict[str, type] = {}

    def register(self, name: str, component_class: type) -> None:
        """Register a component class under a given name.

        Args:
            name: Lookup key for the component.
            component_class: The class to register.
        """
        self._registry[name] = component_class

    def get(self, name: str) -> type:
        """Retrieve a registered component class.

        Args:
            name: The name the component was registered under.

        Returns:
            The registered component class.

        Raises:
            RegistryError: If no component is registered under that name.
        """
        if name not in self._registry:
            available = ", ".join(sorted(self._registry.keys()))
            raise RegistryError(
                f"Component '{name}' not found. Available: {available}"
            )
        return self._registry[name]

    def build(self, name: str, **kwargs: Any) -> Any:
        """Instantiate a registered component.

        Args:
            name: The registered component name.
            **kwargs: Constructor arguments passed to the component.

        Returns:
            An instance of the registered component class.
        """
        cls = self.get(name)
        return cls(**kwargs)

    def list_components(self) -> list[str]:
        """Return a sorted list of registered component names."""
        return sorted(self._registry.keys())


# Global registry instance
registry = ComponentRegistry()
