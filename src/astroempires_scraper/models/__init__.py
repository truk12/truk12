"""
Data models for AstroEmpires resources and building states.
"""

from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


class ResourceData(BaseModel):
    """Model for resource data with timestamp."""
    
    model_config = ConfigDict(
        json_encoders={
            datetime: lambda v: v.isoformat()
        }
    )
    
    energy: float = Field(description="Current energy amount")
    metal: float = Field(description="Current metal amount")
    crystal: float = Field(description="Current crystal amount")
    credits: float = Field(description="Current credits amount")
    timestamp: datetime = Field(default_factory=datetime.now, description="When data was captured")


class BuildingInfo(BaseModel):
    """Model for individual building information."""
    
    model_config = ConfigDict(
        json_encoders={
            datetime: lambda v: v.isoformat() if v else None
        }
    )
    
    name: str = Field(description="Building name")
    level: int = Field(description="Current building level")
    is_upgrading: bool = Field(default=False, description="Whether building is currently upgrading")
    upgrade_completion: Optional[datetime] = Field(default=None, description="When upgrade completes")


class BuildingState(BaseModel):
    """Model for complete building state with timestamp."""
    
    buildings: Dict[str, BuildingInfo] = Field(description="Dictionary of building information")
    timestamp: datetime = Field(default_factory=datetime.now, description="When data was captured")
    
    def get_building(self, name: str) -> Optional[BuildingInfo]:
        """Get building info by name."""
        return self.buildings.get(name)
    
    def get_upgrading_buildings(self) -> list[BuildingInfo]:
        """Get all buildings currently upgrading."""
        return [building for building in self.buildings.values() if building.is_upgrading]


class GameState(BaseModel):
    """Complete game state including resources and buildings."""
    
    resources: ResourceData = Field(description="Current resource data")
    buildings: BuildingState = Field(description="Current building state")
    timestamp: datetime = Field(default_factory=datetime.now, description="When snapshot was taken")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "resources": self.resources.model_dump(),
            "buildings": self.buildings.model_dump(),
            "timestamp": self.timestamp.isoformat()
        }
