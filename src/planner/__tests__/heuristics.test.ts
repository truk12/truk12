import { BuildingHeuristics } from '../heuristics';
import { BuildingType, CelestialType, CelestialBody } from '../../types/buildings';
import { ResourceSnapshot, ResourceType } from '../../types/resources';

describe('BuildingHeuristics', () => {
  const mockCelestialPlanet: CelestialBody = {
    id: 'planet-1',
    type: CelestialType.PLANET,
    name: 'Earth',
    coordinates: { galaxy: 1, system: 1, position: 1 }
  };

  const mockCelestialMoon: CelestialBody = {
    id: 'moon-1',
    type: CelestialType.MOON,
    name: 'Moon',
    coordinates: { galaxy: 1, system: 1, position: 1 }
  };

  const createMockResources = (metalUsage: number = 0.5): ResourceSnapshot => ({
    quantities: {
      [ResourceType.METAL]: 100000 * metalUsage,
      [ResourceType.CRYSTAL]: 80000 * metalUsage,
      [ResourceType.DEUTERIUM]: 60000 * metalUsage,
      [ResourceType.ENERGY]: 50000
    },
    capacities: {
      [ResourceType.METAL]: 100000,
      [ResourceType.CRYSTAL]: 80000,
      [ResourceType.DEUTERIUM]: 60000
    },
    production: {
      [ResourceType.METAL]: 100,
      [ResourceType.CRYSTAL]: 80,
      [ResourceType.DEUTERIUM]: 60,
      [ResourceType.ENERGY]: 50
    },
    timestamp: Date.now()
  });

  describe('Economy Building Priority', () => {
    it('should give higher priority to lower level buildings', () => {
      const resources = createMockResources();
      
      const score1 = BuildingHeuristics.getEconomyBuildingPriority(
        BuildingType.METAL_MINE,
        1,
        resources,
        mockCelestialPlanet
      );
      
      const score2 = BuildingHeuristics.getEconomyBuildingPriority(
        BuildingType.METAL_MINE,
        20,
        resources,
        mockCelestialPlanet
      );

      expect(score1).toBeGreaterThan(score2);
    });

    it('should give priority to energy-producing buildings', () => {
      const resources = createMockResources();
      
      const solarScore = BuildingHeuristics.getEconomyBuildingPriority(
        BuildingType.SOLAR_PLANT,
        1,
        resources,
        mockCelestialPlanet
      );
      
      const mineScore = BuildingHeuristics.getEconomyBuildingPriority(
        BuildingType.METAL_MINE,
        1,
        resources,
        mockCelestialPlanet
      );

      expect(solarScore).toBeGreaterThan(mineScore);
    });

    it('should prioritize economy buildings when storage is nearly full', () => {
      const resources = createMockResources(0.95);
      
      const score = BuildingHeuristics.getEconomyBuildingPriority(
        BuildingType.METAL_MINE,
        1,
        resources,
        mockCelestialPlanet
      );

      expect(score).toBeGreaterThan(100);
    });

    it('should return 0 for solar plant on moon', () => {
      const resources = createMockResources();
      
      const score = BuildingHeuristics.getEconomyBuildingPriority(
        BuildingType.SOLAR_PLANT,
        1,
        resources,
        mockCelestialMoon
      );

      expect(score).toBe(0);
    });
  });

  describe('Storage Building Priority', () => {
    it('should have low priority when storage is empty', () => {
      const resources = createMockResources(0.1);
      
      const score = BuildingHeuristics.getStorageBuildingPriority(
        BuildingType.METAL_STORAGE,
        1,
        resources
      );

      expect(score).toBeLessThan(100);
    });

    it('should have high priority when storage is nearly full', () => {
      const resources = createMockResources(0.95);
      
      const score = BuildingHeuristics.getStorageBuildingPriority(
        BuildingType.CRYSTAL_STORAGE,
        1,
        resources
      );

      expect(score).toBeGreaterThan(150);
    });

    it('should prioritize storage more when utilization is critical', () => {
      const lowUtil = createMockResources(0.7);
      const highUtil = createMockResources(0.95);
      
      const lowScore = BuildingHeuristics.getStorageBuildingPriority(
        BuildingType.DEUTERIUM_TANK,
        1,
        lowUtil
      );
      
      const highScore = BuildingHeuristics.getStorageBuildingPriority(
        BuildingType.DEUTERIUM_TANK,
        1,
        highUtil
      );

      expect(highScore).toBeGreaterThan(lowScore);
    });
  });

  describe('Defense Building Priority', () => {
    it('should return non-zero scores for defense buildings', () => {
      const score = BuildingHeuristics.getDefenseBuildingPriority(
        BuildingType.LIGHT_LASER,
        1
      );

      expect(score).toBeGreaterThan(0);
    });

    it('should have higher priority for lower levels', () => {
      const score1 = BuildingHeuristics.getDefenseBuildingPriority(
        BuildingType.HEAVY_LASER,
        1
      );
      
      const score2 = BuildingHeuristics.getDefenseBuildingPriority(
        BuildingType.HEAVY_LASER,
        5
      );

      expect(score1).toBeGreaterThan(score2);
    });
  });

  describe('Queue Priorities', () => {
    it('should combine category scores correctly', () => {
      const resources = createMockResources();
      
      const score = BuildingHeuristics.getQueuePriorities(
        BuildingType.METAL_MINE,
        0,
        1,
        resources,
        mockCelestialPlanet
      );

      expect(score).toBeGreaterThan(0);
    });

    it('should boost priority for nearly completed buildings', () => {
      const resources = createMockResources();
      
      const score1 = BuildingHeuristics.getQueuePriorities(
        BuildingType.METAL_MINE,
        0,
        1,
        resources,
        mockCelestialPlanet
      );
      
      const score2 = BuildingHeuristics.getQueuePriorities(
        BuildingType.METAL_MINE,
        0,
        5,
        resources,
        mockCelestialPlanet
      );

      expect(score1).toBeGreaterThan(score2);
    });
  });

  describe('Storage Utilization', () => {
    it('should calculate correct utilization', () => {
      const resources = createMockResources(0.5);
      const util = BuildingHeuristics.calculateStorageUtilization(resources);
      
      expect(util).toBeCloseTo(0.5, 1);
    });

    it('should return max utilization among resources', () => {
      const resources: ResourceSnapshot = {
        quantities: {
          [ResourceType.METAL]: 50000,
          [ResourceType.CRYSTAL]: 79000, // High
          [ResourceType.DEUTERIUM]: 30000,
          [ResourceType.ENERGY]: 50000
        },
        capacities: {
          [ResourceType.METAL]: 100000,
          [ResourceType.CRYSTAL]: 80000,
          [ResourceType.DEUTERIUM]: 60000
        },
        production: {},
        timestamp: Date.now()
      };

      const util = BuildingHeuristics.calculateStorageUtilization(resources);
      expect(util).toBeCloseTo(0.9875, 2);
    });
  });

  describe('Resource Gather Time Estimation', () => {
    it('should return 0 if resources are available', () => {
      const required = { metal: 1000, crystal: 500 };
      const current = { metal: 2000, crystal: 1000 };
      const production = { metal: 100, crystal: 50 };

      const time = BuildingHeuristics.estimateResourceGatherTime(
        required,
        current,
        production
      );

      expect(time).toBe(0);
    });

    it('should calculate time based on slowest resource', () => {
      const required = { metal: 2000, crystal: 1000 };
      const current = { metal: 1000, crystal: 1000 };
      const production = { metal: 100, crystal: 1000 };

      const time = BuildingHeuristics.estimateResourceGatherTime(
        required,
        current,
        production
      );

      // Need 1000 metal at 100/hour = 10 hours = 36000 seconds
      expect(time).toBe(36000);
    });

    it('should return Infinity if resource cannot be produced', () => {
      const required = { metal: 1000 };
      const current = { metal: 500 };
      const production = { metal: 0 };

      const time = BuildingHeuristics.estimateResourceGatherTime(
        required,
        current,
        production
      );

      expect(time).toBe(Infinity);
    });
  });

  describe('Celestial Restrictions', () => {
    it('should allow solar plant only on planets', () => {
      expect(BuildingHeuristics.canBuildOnCelestial(BuildingType.SOLAR_PLANT, CelestialType.PLANET)).toBe(true);
      expect(BuildingHeuristics.canBuildOnCelestial(BuildingType.SOLAR_PLANT, CelestialType.MOON)).toBe(false);
    });

    it('should allow rocket launcher only on planets', () => {
      expect(BuildingHeuristics.canBuildOnCelestial(BuildingType.ROCKET_LAUNCHER, CelestialType.PLANET)).toBe(true);
      expect(BuildingHeuristics.canBuildOnCelestial(BuildingType.ROCKET_LAUNCHER, CelestialType.MOON)).toBe(false);
    });

    it('should allow most buildings on both planets and moons', () => {
      expect(BuildingHeuristics.canBuildOnCelestial(BuildingType.METAL_MINE, CelestialType.PLANET)).toBe(true);
      expect(BuildingHeuristics.canBuildOnCelestial(BuildingType.METAL_MINE, CelestialType.MOON)).toBe(true);
    });
  });
});
