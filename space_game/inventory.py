"""Standalone alternatives from the early inventory sketches."""
from dataclasses import dataclass, field
from enum import Enum
from .resources import quantity


class ResourceType(str, Enum):
    IRON = "iron"
    COAL = "coal"
    STEEL = "steel"


@dataclass
class ResourceState:
    quantity: float = 0
    production: float = 0
    consumption: float = 0
    price: float = 0
    storage_limit: float = float("inf")


@dataclass
class ResourceInventory:
    items: dict[ResourceType, ResourceState] = field(default_factory=dict)

    def get(self, resource):
        return self.items.get(resource, ResourceState()).quantity

    def add(self, resource, amount):
        value = quantity(self.get(resource) + quantity(amount))
        item = self.items.setdefault(resource, ResourceState())
        if value > item.storage_limit:
            raise ValueError("Storage full")
        item.quantity = value

    def remove(self, resource, amount):
        value = quantity(self.get(resource) - quantity(amount))
        self.items.setdefault(resource, ResourceState()).quantity = value


@dataclass
class Player:
    name: str
    resources: ResourceInventory = field(default_factory=ResourceInventory)


def get_resource(players, player_name, resource_name):
    """Legacy flat player -> resource -> quantity mapping."""
    return players.get(player_name, {}).get(resource_name, 0)
