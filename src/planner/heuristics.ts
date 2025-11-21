import { BuildingType, CelestialType, CelestialBody } from '../types/buildings';
import { ResourceSnapshot, ResourceType } from '../types/resources';
import { BuildingInfo } from '../types/buildings';

/**
 * Priority score for a building based on current state and heuristics
 */
export interface BuildingPriorityScore {
  building: BuildingType;
  score: number;
  reason: string;
}

/**
 * Heuristics for deciding which buildings to prioritize
 */
export class BuildingHeuristics {
  /**
   * Calculate priority score for economy buildings (resource production)
   * Higher scores mean higher priority
   */
  static getEconomyBuildingPriority(
    buildingType: BuildingType,
    currentLevel: number,
    resources: ResourceSnapshot,
    celestialBody: CelestialBody
  ): number {
    if (!this.isEconomyBuilding(buildingType)) {
      return 0;
    }

    // Check celestial type restrictions
    if (buildingType === BuildingType.SOLAR_PLANT && celestialBody.type !== CelestialType.PLANET) {
      return 0;
    }

    let baseScore = 100;

    // Prioritize lower level buildings for exponential growth
    if (currentLevel < 5) {
      baseScore += 150;
    } else if (currentLevel < 10) {
      baseScore += 100;
    } else if (currentLevel < 15) {
      baseScore += 50;
    }

    // Factor in resource scarcity
    const storageUtilization = this.calculateStorageUtilization(resources);
    if (storageUtilization > 0.8) {
      baseScore += 50; // High resource accumulation suggests production buildings
    }

    // Energy production is critical
    if (buildingType === BuildingType.SOLAR_PLANT || buildingType === BuildingType.FUSION_REACTOR) {
      baseScore += 200;
    }

    return baseScore;
  }

  /**
   * Calculate priority score for storage buildings
   */
  static getStorageBuildingPriority(
    buildingType: BuildingType,
    currentLevel: number,
    resources: ResourceSnapshot
  ): number {
    if (!this.isStorageBuilding(buildingType)) {
      return 0;
    }

    const storageUtilization = this.calculateStorageUtilization(resources);
    let baseScore = 50;

    // Higher priority if storage is nearly full
    if (storageUtilization > 0.9) {
      baseScore += 200;
    } else if (storageUtilization > 0.7) {
      baseScore += 100;
    }

    return baseScore;
  }

  /**
   * Calculate priority score for defense buildings
   */
  static getDefenseBuildingPriority(
    buildingType: BuildingType,
    currentLevel: number
  ): number {
    if (!this.isDefenseBuilding(buildingType)) {
      return 0;
    }

    let baseScore = 30;

    // Increase priority for higher level defense buildings
    if (currentLevel < 3) {
      baseScore += 50;
    }

    return baseScore;
  }

  /**
   * Calculate priority score for all queued buildings
   */
  static getQueuePriorities(
    buildingType: BuildingType,
    currentLevel: number,
    targetLevel: number,
    resources: ResourceSnapshot,
    celestialBody: CelestialBody
  ): number {
    let totalScore = 0;

    // Category-specific scores
    totalScore += this.getEconomyBuildingPriority(buildingType, currentLevel, resources, celestialBody);
    totalScore += this.getStorageBuildingPriority(buildingType, currentLevel, resources);
    totalScore += this.getDefenseBuildingPriority(buildingType, currentLevel);

    // Progress bonus: prioritize buildings closer to completion
    const remainingLevels = targetLevel - currentLevel;
    if (remainingLevels === 1) {
      totalScore += 50;
    }

    return Math.max(0, totalScore);
  }

  /**
   * Calculate storage utilization percentage (0-1)
   */
  static calculateStorageUtilization(resources: ResourceSnapshot): number {
    const { quantities, capacities } = resources;
    const metalUtil = quantities[ResourceType.METAL] / capacities[ResourceType.METAL];
    const crystalUtil = quantities[ResourceType.CRYSTAL] / capacities[ResourceType.CRYSTAL];
    const deuteriumUtil = quantities[ResourceType.DEUTERIUM] / capacities[ResourceType.DEUTERIUM];

    return Math.max(metalUtil, crystalUtil, deuteriumUtil);
  }

  /**
   * Estimate time to gather required resources based on production
   */
  static estimateResourceGatherTime(
    required: Record<string, number>,
    current: Record<string, number>,
    production: Record<string, number>
  ): number {
    let maxTimeHours = 0;

    for (const [resource, amount] of Object.entries(required)) {
      const currentAmount = current[resource] || 0;
      const productionRate = production[resource] || 0;

      if (currentAmount >= amount) {
        // Already have enough
        continue;
      }

      if (productionRate <= 0) {
        // Cannot produce this resource, would need to wait indefinitely
        return Infinity;
      }

      const needed = amount - currentAmount;
      const hoursNeeded = needed / productionRate;
      maxTimeHours = Math.max(maxTimeHours, hoursNeeded);
    }

    return maxTimeHours * 3600; // Convert to seconds
  }

  /**
   * Check if building can be built on the given celestial body
   */
  static canBuildOnCelestial(buildingType: BuildingType, celestialType: CelestialType): boolean {
    const restrictedBuildings: Record<BuildingType, CelestialType | undefined> = {
      [BuildingType.METAL_MINE]: undefined,
      [BuildingType.CRYSTAL_MINE]: undefined,
      [BuildingType.DEUTERIUM_SYNTHESIZER]: undefined,
      [BuildingType.SOLAR_PLANT]: CelestialType.PLANET,
      [BuildingType.FUSION_REACTOR]: undefined,
      [BuildingType.METAL_STORAGE]: undefined,
      [BuildingType.CRYSTAL_STORAGE]: undefined,
      [BuildingType.DEUTERIUM_TANK]: undefined,
      [BuildingType.ROCKET_LAUNCHER]: CelestialType.PLANET,
      [BuildingType.LIGHT_LASER]: undefined,
      [BuildingType.HEAVY_LASER]: undefined,
      [BuildingType.GAUSS_CANNON]: undefined,
      [BuildingType.ION_CANNON]: undefined,
      [BuildingType.PLASMA_TURRET]: undefined,
      [BuildingType.SHIPYARD]: undefined,
      [BuildingType.RESEARCH_LAB]: undefined
    };

    const restriction = restrictedBuildings[buildingType];
    return restriction === undefined || restriction === celestialType;
  }

  /**
   * Check if this is an economy/production building
   */
  private static isEconomyBuilding(buildingType: BuildingType): boolean {
    const economyBuildings = [
      BuildingType.METAL_MINE,
      BuildingType.CRYSTAL_MINE,
      BuildingType.DEUTERIUM_SYNTHESIZER,
      BuildingType.SOLAR_PLANT,
      BuildingType.FUSION_REACTOR
    ];
    return economyBuildings.includes(buildingType);
  }

  /**
   * Check if this is a storage building
   */
  private static isStorageBuilding(buildingType: BuildingType): boolean {
    const storageBuildings = [
      BuildingType.METAL_STORAGE,
      BuildingType.CRYSTAL_STORAGE,
      BuildingType.DEUTERIUM_TANK
    ];
    return storageBuildings.includes(buildingType);
  }

  /**
   * Check if this is a defense building
   */
  private static isDefenseBuilding(buildingType: BuildingType): boolean {
    const defenseBuildings = [
      BuildingType.ROCKET_LAUNCHER,
      BuildingType.LIGHT_LASER,
      BuildingType.HEAVY_LASER,
      BuildingType.GAUSS_CANNON,
      BuildingType.ION_CANNON,
      BuildingType.PLASMA_TURRET
    ];
    return defenseBuildings.includes(buildingType);
  }
}
