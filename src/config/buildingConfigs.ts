import {
  BuildingType,
  BuildingConfig,
  UpgradeCost,
} from '../types';

/**
 * Generate upgrade costs based on building level
 * Uses exponential scaling for resource requirements
 */
function generateUpgradeCosts(
  maxLevel: number,
  baseCost: { wood: number; stone: number; iron: number; gold: number }
): UpgradeCost[] {
  const costs: UpgradeCost[] = [];
  for (let level = 1; level <= maxLevel; level++) {
    const multiplier = Math.pow(1.1, level - 1);
    costs.push({
      level,
      wood: Math.floor(baseCost.wood * multiplier),
      stone: Math.floor(baseCost.stone * multiplier),
      iron: Math.floor(baseCost.iron * multiplier),
      gold: Math.floor(baseCost.gold * multiplier),
      time: Math.ceil(30 * multiplier), // 30 seconds base
    });
  }
  return costs;
}

/**
 * Building configurations defining characteristics, costs, and prerequisites
 */
export const BUILDING_CONFIGS: Record<BuildingType, BuildingConfig> = {
  [BuildingType.FARM]: {
    type: BuildingType.FARM,
    maxLevel: 30,
    upgradeCosts: generateUpgradeCosts(30, {
      wood: 100,
      stone: 50,
      iron: 0,
      gold: 10,
    }),
    category: 'economy',
    priority: 60,
  },
  [BuildingType.WORKSHOP]: {
    type: BuildingType.WORKSHOP,
    maxLevel: 25,
    upgradeCosts: generateUpgradeCosts(25, {
      wood: 150,
      stone: 100,
      iron: 50,
      gold: 20,
    }),
    prerequisites: [
      {
        building: BuildingType.FARM,
        minLevel: 3,
      },
    ],
    category: 'economy',
    priority: 50,
  },
  [BuildingType.BARRACKS]: {
    type: BuildingType.BARRACKS,
    maxLevel: 25,
    upgradeCosts: generateUpgradeCosts(25, {
      wood: 200,
      stone: 100,
      iron: 80,
      gold: 40,
    }),
    prerequisites: [
      {
        building: BuildingType.FARM,
        minLevel: 5,
      },
    ],
    category: 'military',
    priority: 70,
  },
  [BuildingType.STABLE]: {
    type: BuildingType.STABLE,
    maxLevel: 20,
    upgradeCosts: generateUpgradeCosts(20, {
      wood: 250,
      stone: 150,
      iron: 100,
      gold: 50,
    }),
    prerequisites: [
      {
        building: BuildingType.BARRACKS,
        minLevel: 5,
      },
    ],
    category: 'military',
    priority: 65,
  },
  [BuildingType.WALL]: {
    type: BuildingType.WALL,
    maxLevel: 30,
    upgradeCosts: generateUpgradeCosts(30, {
      wood: 120,
      stone: 200,
      iron: 50,
      gold: 15,
    }),
    prerequisites: [
      {
        building: BuildingType.FARM,
        minLevel: 2,
      },
    ],
    category: 'defense',
    priority: 55,
  },
  [BuildingType.TOWER]: {
    type: BuildingType.TOWER,
    maxLevel: 20,
    upgradeCosts: generateUpgradeCosts(20, {
      wood: 100,
      stone: 300,
      iron: 150,
      gold: 80,
    }),
    prerequisites: [
      {
        building: BuildingType.WALL,
        minLevel: 10,
      },
      {
        building: BuildingType.BARRACKS,
        minLevel: 8,
      },
    ],
    category: 'defense',
    priority: 48,
  },
};

export default BUILDING_CONFIGS;
