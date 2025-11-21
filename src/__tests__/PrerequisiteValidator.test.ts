import {
  validateUpgradePrerequisites,
  getMissingPrerequisites,
} from '../utils/PrerequisiteValidator';
import { BuildingType, BuildingLevel } from '../types';

describe('PrerequisiteValidator', () => {
  let buildings: BuildingLevel[];

  beforeEach(() => {
    buildings = [
      { building: BuildingType.FARM, currentLevel: 0, maxLevel: 30 },
      { building: BuildingType.WORKSHOP, currentLevel: 0, maxLevel: 25 },
      { building: BuildingType.BARRACKS, currentLevel: 0, maxLevel: 25 },
      { building: BuildingType.STABLE, currentLevel: 0, maxLevel: 20 },
      { building: BuildingType.WALL, currentLevel: 0, maxLevel: 30 },
      { building: BuildingType.TOWER, currentLevel: 0, maxLevel: 20 },
    ];
  });

  describe('validateUpgradePrerequisites', () => {
    it('should validate buildings with no prerequisites', () => {
      const result = validateUpgradePrerequisites(BuildingType.FARM, 2, buildings);
      expect(result.valid).toBe(true);
    });

    it('should reject upgrade when prerequisites are not met', () => {
      // Workshop requires Farm level 3
      buildings[0]!.currentLevel = 2;

      const result = validateUpgradePrerequisites(
        BuildingType.WORKSHOP,
        1,
        buildings
      );
      expect(result.valid).toBe(false);
      expect(result.reason).toContain('requires level 3');
    });

    it('should allow upgrade when prerequisites are met', () => {
      // Set Farm to level 3 (Workshop prerequisite)
      buildings[0]!.currentLevel = 3;

      const result = validateUpgradePrerequisites(
        BuildingType.WORKSHOP,
        1,
        buildings
      );
      expect(result.valid).toBe(true);
    });

    it('should validate complex prerequisites', () => {
      // Tower requires Wall level 10 AND Barracks level 8
      buildings[4]!.currentLevel = 10; // Wall
      buildings[2]!.currentLevel = 8; // Barracks

      const result = validateUpgradePrerequisites(BuildingType.TOWER, 1, buildings);
      expect(result.valid).toBe(true);
    });

    it('should reject when one prerequisite is missing', () => {
      // Tower requires Wall level 10 AND Barracks level 8
      buildings[4]!.currentLevel = 10; // Wall (met)
      buildings[2]!.currentLevel = 5; // Barracks (not met)

      const result = validateUpgradePrerequisites(BuildingType.TOWER, 1, buildings);
      expect(result.valid).toBe(false);
    });

    it('should reject invalid target levels', () => {
      const result1 = validateUpgradePrerequisites(BuildingType.FARM, 0, buildings);
      expect(result1.valid).toBe(false);

      const result2 = validateUpgradePrerequisites(BuildingType.FARM, 31, buildings);
      expect(result2.valid).toBe(false);
    });

    it('should handle invalid building types', () => {
      const result = validateUpgradePrerequisites(
        'invalid' as BuildingType,
        1,
        buildings
      );
      expect(result.valid).toBe(false);
    });
  });

  describe('getMissingPrerequisites', () => {
    it('should return empty array when all prerequisites are met', () => {
      buildings[0]!.currentLevel = 3; // Farm at level 3

      const missing = getMissingPrerequisites(BuildingType.WORKSHOP, 1, buildings);
      expect(missing).toHaveLength(0);
    });

    it('should identify missing prerequisites', () => {
      buildings[0]!.currentLevel = 1; // Farm below requirement

      const missing = getMissingPrerequisites(BuildingType.WORKSHOP, 1, buildings);
      expect(missing).toHaveLength(1);
      expect(missing[0]!.building).toBe(BuildingType.FARM);
      expect(missing[0]!.required).toBe(3);
      expect(missing[0]!.current).toBe(1);
    });

    it('should identify multiple missing prerequisites', () => {
      buildings[4]!.currentLevel = 5; // Wall below requirement
      buildings[2]!.currentLevel = 5; // Barracks below requirement

      const missing = getMissingPrerequisites(BuildingType.TOWER, 1, buildings);
      expect(missing.length).toBeGreaterThan(0);
    });

    it('should return empty array for buildings with no prerequisites', () => {
      const missing = getMissingPrerequisites(BuildingType.FARM, 1, buildings);
      expect(missing).toHaveLength(0);
    });
  });
});
