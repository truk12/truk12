import { getBuildingCost, getBuildTime, BUILDING_REQUIREMENTS } from '../buildingRequirements';
import { BuildingType, CelestialType } from '../../types/buildings';
import { ResourceType } from '../../types/resources';

describe('Building Requirements', () => {
  describe('Building Requirements Data', () => {
    it('should have requirements for all building types', () => {
      const buildingTypes = Object.values(BuildingType);
      
      for (const type of buildingTypes) {
        expect(BUILDING_REQUIREMENTS[type as BuildingType]).toBeDefined();
      }
    });

    it('should have valid cost structure', () => {
      const building = BUILDING_REQUIREMENTS[BuildingType.METAL_MINE];
      
      expect(building.baseCost).toBeDefined();
      expect(building.baseCost[ResourceType.METAL]).toBeGreaterThan(0);
      expect(building.costFactor).toBeGreaterThan(1);
    });

    it('should specify energy production for energy buildings', () => {
      const solar = BUILDING_REQUIREMENTS[BuildingType.SOLAR_PLANT];
      expect(solar.energyProduction).toBeGreaterThan(0);

      const fusion = BUILDING_REQUIREMENTS[BuildingType.FUSION_REACTOR];
      expect(fusion.energyProduction).toBeGreaterThan(0);
    });

    it('should specify resource production for production buildings', () => {
      const metalMine = BUILDING_REQUIREMENTS[BuildingType.METAL_MINE];
      expect(metalMine.resourceProduction).toBeDefined();
      expect(metalMine.resourceProduction![ResourceType.METAL]).toBeGreaterThan(0);
    });

    it('should restrict solar plant to planets', () => {
      const solar = BUILDING_REQUIREMENTS[BuildingType.SOLAR_PLANT];
      expect(solar.celestialRestriction).toBe(CelestialType.PLANET);
    });

    it('should restrict rocket launcher to planets', () => {
      const rocket = BUILDING_REQUIREMENTS[BuildingType.ROCKET_LAUNCHER];
      expect(rocket.celestialRestriction).toBe(CelestialType.PLANET);
    });
  });

  describe('Cost Calculation', () => {
    it('should calculate level 1 cost correctly', () => {
      const cost = getBuildingCost(BuildingType.METAL_MINE, 1);
      const baseCost = BUILDING_REQUIREMENTS[BuildingType.METAL_MINE].baseCost;

      expect(cost.metal).toBe(baseCost[ResourceType.METAL]);
      expect(cost.crystal).toBe(baseCost[ResourceType.CRYSTAL]);
    });

    it('should increase cost with level', () => {
      const cost1 = getBuildingCost(BuildingType.METAL_MINE, 1);
      const cost2 = getBuildingCost(BuildingType.METAL_MINE, 2);
      const cost3 = getBuildingCost(BuildingType.METAL_MINE, 3);

      expect(cost2.metal).toBeGreaterThan(cost1.metal);
      expect(cost3.metal).toBeGreaterThan(cost2.metal);
    });

    it('should apply exponential cost factor', () => {
      const building = BUILDING_REQUIREMENTS[BuildingType.METAL_MINE];
      const factor = building.costFactor;
      
      const cost1 = getBuildingCost(BuildingType.METAL_MINE, 1);
      const cost2 = getBuildingCost(BuildingType.METAL_MINE, 2);

      const expectedCost2 = Math.ceil(building.baseCost[ResourceType.METAL] * factor);
      expect(cost2.metal).toBe(expectedCost2);
    });

    it('should handle high level costs', () => {
      const cost10 = getBuildingCost(BuildingType.METAL_MINE, 10);
      expect(cost10.metal).toBeGreaterThan(0);
      expect(Number.isFinite(cost10.metal)).toBe(true);
    });

    it('should throw error for unknown building type', () => {
      expect(() => {
        getBuildingCost('unknown_building' as BuildingType, 1);
      }).toThrow();
    });
  });

  describe('Build Time Calculation', () => {
    it('should calculate level 1 build time correctly', () => {
      const buildTime = getBuildTime(BuildingType.METAL_MINE, 1);
      const baseTime = BUILDING_REQUIREMENTS[BuildingType.METAL_MINE].buildTime;

      expect(buildTime).toBe(baseTime);
    });

    it('should increase build time slightly with level', () => {
      const time1 = getBuildTime(BuildingType.METAL_MINE, 1);
      const time2 = getBuildTime(BuildingType.METAL_MINE, 2);
      const time10 = getBuildTime(BuildingType.METAL_MINE, 10);

      expect(time2).toBeGreaterThanOrEqual(time1);
      expect(time10).toBeGreaterThan(time1);
    });

    it('should apply consistent time scaling', () => {
      const building = BUILDING_REQUIREMENTS[BuildingType.METAL_MINE];
      const time1 = getBuildTime(BuildingType.METAL_MINE, 1);
      const time2 = getBuildTime(BuildingType.METAL_MINE, 2);

      // Should increase by approximately 5% per level
      const expectedTime2 = Math.ceil(building.buildTime * 1.05);
      expect(time2).toBe(expectedTime2);
    });

    it('should throw error for unknown building type', () => {
      expect(() => {
        getBuildTime('unknown_building' as BuildingType, 1);
      }).toThrow();
    });
  });

  describe('Different Building Categories', () => {
    it('should have higher cost for storage buildings', () => {
      const mineCost = getBuildingCost(BuildingType.METAL_MINE, 1);
      const storageCost = getBuildingCost(BuildingType.METAL_STORAGE, 1);

      expect(storageCost.metal).toBeGreaterThan(mineCost.metal);
    });

    it('should have high cost for advanced buildings', () => {
      const fusionCost = getBuildingCost(BuildingType.FUSION_REACTOR, 1);
      const mineCost = getBuildingCost(BuildingType.METAL_MINE, 1);

      expect(fusionCost.metal).toBeGreaterThan(mineCost.metal);
    });

    it('should have high cost for defense buildings', () => {
      const cannonCost = getBuildingCost(BuildingType.GAUSS_CANNON, 1);
      const mineCost = getBuildingCost(BuildingType.METAL_MINE, 1);

      expect(cannonCost.metal).toBeGreaterThan(mineCost.metal);
    });

    it('should require all resources for advanced buildings', () => {
      const cost = getBuildingCost(BuildingType.FUSION_REACTOR, 1);
      
      expect(cost.metal).toBeGreaterThan(0);
      expect(cost.crystal).toBeGreaterThan(0);
      expect(cost.deuterium).toBeGreaterThan(0);
    });
  });
});
