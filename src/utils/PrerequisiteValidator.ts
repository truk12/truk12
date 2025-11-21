import { BuildingType, BuildingLevel } from '../types';
import BUILDING_CONFIGS from '../config/buildingConfigs';

/**
 * Result of prerequisite validation
 */
export interface PrerequisiteValidationResult {
  valid: boolean;
  reason?: string;
}

/**
 * Validates if a building upgrade meets all prerequisites
 */
export function validateUpgradePrerequisites(
  building: BuildingType,
  targetLevel: number,
  currentBuildings: BuildingLevel[]
): PrerequisiteValidationResult {
  const config = BUILDING_CONFIGS[building];

  if (!config) {
    return {
      valid: false,
      reason: `No configuration found for building: ${building}`,
    };
  }

  // Check if target level is valid
  if (targetLevel < 1 || targetLevel > config.maxLevel) {
    return {
      valid: false,
      reason: `Invalid target level ${targetLevel} for ${building}. Max: ${config.maxLevel}`,
    };
  }

  // If no prerequisites, it's valid
  if (!config.prerequisites || config.prerequisites.length === 0) {
    return { valid: true };
  }

  // Check each prerequisite
  for (const prerequisite of config.prerequisites) {
    const prerequisiteBuilding = currentBuildings.find(
      (b) => b.building === prerequisite.building
    );

    if (!prerequisiteBuilding) {
      return {
        valid: false,
        reason: `Prerequisite building ${prerequisite.building} not found`,
      };
    }

    if (prerequisiteBuilding.currentLevel < prerequisite.minLevel) {
      return {
        valid: false,
        reason: `Prerequisite ${prerequisite.building} requires level ${prerequisite.minLevel}, current: ${prerequisiteBuilding.currentLevel}`,
      };
    }
  }

  return { valid: true };
}

/**
 * Get all missing prerequisites for a building upgrade
 */
export function getMissingPrerequisites(
  building: BuildingType,
  targetLevel: number,
  currentBuildings: BuildingLevel[]
): Array<{ building: BuildingType; required: number; current: number }> {
  const config = BUILDING_CONFIGS[building];
  const missing: Array<{ building: BuildingType; required: number; current: number }> = [];

  if (!config || !config.prerequisites) {
    return missing;
  }

  for (const prerequisite of config.prerequisites) {
    const prerequisiteBuilding = currentBuildings.find(
      (b) => b.building === prerequisite.building
    );

    if (!prerequisiteBuilding || prerequisiteBuilding.currentLevel < prerequisite.minLevel) {
      const current = prerequisiteBuilding?.currentLevel ?? 0;
      missing.push({
        building: prerequisite.building,
        required: prerequisite.minLevel,
        current,
      });
    }
  }

  return missing;
}
