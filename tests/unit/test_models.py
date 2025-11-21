"""
Tests for data models.
"""

import pytest
from datetime import datetime, timedelta
from pydantic import ValidationError

from astroempires_scraper.models import ResourceData, BuildingInfo, BuildingState, GameState


class TestResourceData:
    """Test ResourceData model."""
    
    def test_resource_data_creation(self):
        """Test creating resource data with valid values."""
        resources = ResourceData(
            energy=1000.5,
            metal=2500.0,
            crystal=750.25,
            credits=5000
        )
        
        assert resources.energy == 1000.5
        assert resources.metal == 2500.0
        assert resources.crystal == 750.25
        assert resources.credits == 5000.0
        assert isinstance(resources.timestamp, datetime)
    
    def test_resource_data_defaults(self):
        """Test resource data with default timestamp."""
        before = datetime.now()
        resources = ResourceData(energy=100, metal=200, crystal=300, credits=400)
        after = datetime.now()
        
        assert before <= resources.timestamp <= after
    
    def test_resource_data_serialization(self):
        """Test resource data serialization."""
        resources = ResourceData(energy=100, metal=200, crystal=300, credits=400)
        data = resources.model_dump()
        
        assert data['energy'] == 100
        assert data['metal'] == 200
        assert data['crystal'] == 300
        assert data['credits'] == 400
        assert 'timestamp' in data


class TestBuildingInfo:
    """Test BuildingInfo model."""
    
    def test_building_info_creation(self):
        """Test creating building info."""
        building = BuildingInfo(
            name="Solar Plant",
            level=5,
            is_upgrading=False
        )
        
        assert building.name == "Solar Plant"
        assert building.level == 5
        assert building.is_upgrading is False
        assert building.upgrade_completion is None
    
    def test_building_info_upgrading(self):
        """Test building info with upgrade in progress."""
        completion_time = datetime.now() + timedelta(hours=2)
        building = BuildingInfo(
            name="Metal Mine",
            level=3,
            is_upgrading=True,
            upgrade_completion=completion_time
        )
        
        assert building.name == "Metal Mine"
        assert building.level == 3
        assert building.is_upgrading is True
        assert building.upgrade_completion == completion_time


class TestBuildingState:
    """Test BuildingState model."""
    
    def test_building_state_creation(self):
        """Test creating building state."""
        buildings = {
            "Solar Plant": BuildingInfo(name="Solar Plant", level=5),
            "Metal Mine": BuildingInfo(name="Metal Mine", level=3, is_upgrading=True)
        }
        
        state = BuildingState(buildings=buildings)
        
        assert len(state.buildings) == 2
        assert state.get_building("Solar Plant").level == 5
        assert state.get_building("Metal Mine").is_upgrading is True
        assert state.get_building("Nonexistent") is None
    
    def test_get_upgrading_buildings(self):
        """Test getting upgrading buildings."""
        buildings = {
            "Solar Plant": BuildingInfo(name="Solar Plant", level=5),
            "Metal Mine": BuildingInfo(name="Metal Mine", level=3, is_upgrading=True),
            "Crystal Mine": BuildingInfo(name="Crystal Mine", level=2, is_upgrading=True)
        }
        
        state = BuildingState(buildings=buildings)
        upgrading = state.get_upgrading_buildings()
        
        assert len(upgrading) == 2
        assert all(b.is_upgrading for b in upgrading)
    
    def test_empty_building_state(self):
        """Test empty building state."""
        state = BuildingState(buildings={})
        
        assert len(state.buildings) == 0
        assert len(state.get_upgrading_buildings()) == 0


class TestGameState:
    """Test GameState model."""
    
    def test_game_state_creation(self):
        """Test creating game state."""
        resources = ResourceData(energy=1000, metal=2000, crystal=500, credits=10000)
        buildings = {
            "Solar Plant": BuildingInfo(name="Solar Plant", level=5)
        }
        building_state = BuildingState(buildings=buildings)
        
        game_state = GameState(resources=resources, buildings=building_state)
        
        assert game_state.resources == resources
        assert game_state.buildings == building_state
        assert isinstance(game_state.timestamp, datetime)
    
    def test_game_state_to_dict(self):
        """Test game state serialization."""
        resources = ResourceData(energy=1000, metal=2000, crystal=500, credits=10000)
        buildings = {
            "Solar Plant": BuildingInfo(name="Solar Plant", level=5)
        }
        building_state = BuildingState(buildings=buildings)
        
        game_state = GameState(resources=resources, buildings=building_state)
        data = game_state.to_dict()
        
        assert 'resources' in data
        assert 'buildings' in data
        assert 'timestamp' in data
        assert data['resources']['energy'] == 1000
        assert data['buildings']['buildings']['Solar Plant']['level'] == 5
