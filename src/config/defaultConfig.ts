import { UpgradeControllerConfig, UpgradeStrategy, BuildingType } from '../types';

/**
 * Create a default upgrade controller configuration
 */
export function createDefaultConfig(): UpgradeControllerConfig {
  return {
    enabled: true,
    strategy: UpgradeStrategy.BALANCED,
    buildingPriorities: new Map<BuildingType, number>([
      [BuildingType.FARM, 60],
      [BuildingType.WORKSHOP, 50],
      [BuildingType.BARRACKS, 70],
      [BuildingType.STABLE, 65],
      [BuildingType.WALL, 55],
      [BuildingType.TOWER, 48],
    ]),
    resourceThresholds: {
      wood: 100,
      stone: 100,
      iron: 50,
      gold: 20,
    },
    maxActionsPerRound: 3,
    updateInterval: 5000, // 5 seconds
    logResults: true,
  };
}

/**
 * Create an economy-focused configuration
 */
export function createEconomyConfig(): UpgradeControllerConfig {
  return {
    ...createDefaultConfig(),
    strategy: UpgradeStrategy.ECONOMY_FIRST,
    buildingPriorities: new Map<BuildingType, number>([
      [BuildingType.FARM, 90],
      [BuildingType.WORKSHOP, 85],
      [BuildingType.BARRACKS, 40],
      [BuildingType.STABLE, 35],
      [BuildingType.WALL, 30],
      [BuildingType.TOWER, 25],
    ]),
  };
}

/**
 * Create a military-focused configuration
 */
export function createMilitaryConfig(): UpgradeControllerConfig {
  return {
    ...createDefaultConfig(),
    strategy: UpgradeStrategy.MILITARY_FIRST,
    buildingPriorities: new Map<BuildingType, number>([
      [BuildingType.FARM, 40],
      [BuildingType.WORKSHOP, 35],
      [BuildingType.BARRACKS, 95],
      [BuildingType.STABLE, 90],
      [BuildingType.WALL, 60],
      [BuildingType.TOWER, 55],
    ]),
  };
}

/**
 * Create a defense-focused configuration
 */
export function createDefenseConfig(): UpgradeControllerConfig {
  return {
    ...createDefaultConfig(),
    strategy: UpgradeStrategy.DEFENSE_FIRST,
    buildingPriorities: new Map<BuildingType, number>([
      [BuildingType.FARM, 50],
      [BuildingType.WORKSHOP, 45],
      [BuildingType.BARRACKS, 65],
      [BuildingType.STABLE, 60],
      [BuildingType.WALL, 95],
      [BuildingType.TOWER, 90],
    ]),
  };
}
