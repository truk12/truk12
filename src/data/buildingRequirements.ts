import { BuildingRequirements, BuildingType, CelestialType } from '../types/buildings';
import { ResourceType } from '../types/resources';

/**
 * Building requirements database with costs and properties
 */
export const BUILDING_REQUIREMENTS: Record<BuildingType, BuildingRequirements> = {
  // Economy buildings
  [BuildingType.METAL_MINE]: {
    type: BuildingType.METAL_MINE,
    baseCost: {
      [ResourceType.METAL]: 60,
      [ResourceType.CRYSTAL]: 15,
      [ResourceType.DEUTERIUM]: 0,
      [ResourceType.ENERGY]: 0
    },
    costFactor: 1.5,
    buildTime: 30,
    resourceProduction: {
      [ResourceType.METAL]: 30
    }
  },
  [BuildingType.CRYSTAL_MINE]: {
    type: BuildingType.CRYSTAL_MINE,
    baseCost: {
      [ResourceType.METAL]: 48,
      [ResourceType.CRYSTAL]: 24,
      [ResourceType.DEUTERIUM]: 0,
      [ResourceType.ENERGY]: 0
    },
    costFactor: 1.6,
    buildTime: 40,
    resourceProduction: {
      [ResourceType.CRYSTAL]: 20
    }
  },
  [BuildingType.DEUTERIUM_SYNTHESIZER]: {
    type: BuildingType.DEUTERIUM_SYNTHESIZER,
    baseCost: {
      [ResourceType.METAL]: 225,
      [ResourceType.CRYSTAL]: 75,
      [ResourceType.DEUTERIUM]: 0,
      [ResourceType.ENERGY]: 0
    },
    costFactor: 1.5,
    buildTime: 60,
    resourceProduction: {
      [ResourceType.DEUTERIUM]: 10
    }
  },
  [BuildingType.SOLAR_PLANT]: {
    type: BuildingType.SOLAR_PLANT,
    baseCost: {
      [ResourceType.METAL]: 75,
      [ResourceType.CRYSTAL]: 30,
      [ResourceType.DEUTERIUM]: 0,
      [ResourceType.ENERGY]: 0
    },
    costFactor: 1.5,
    buildTime: 45,
    energyProduction: 20,
    celestialRestriction: CelestialType.PLANET
  },
  [BuildingType.FUSION_REACTOR]: {
    type: BuildingType.FUSION_REACTOR,
    baseCost: {
      [ResourceType.METAL]: 900,
      [ResourceType.CRYSTAL]: 360,
      [ResourceType.DEUTERIUM]: 180,
      [ResourceType.ENERGY]: 0
    },
    costFactor: 1.8,
    buildTime: 120,
    energyProduction: 150,
    requiredLevel: {
      [BuildingType.RESEARCH_LAB]: 12
    }
  },
  
  // Storage buildings
  [BuildingType.METAL_STORAGE]: {
    type: BuildingType.METAL_STORAGE,
    baseCost: {
      [ResourceType.METAL]: 1000,
      [ResourceType.CRYSTAL]: 0,
      [ResourceType.DEUTERIUM]: 0,
      [ResourceType.ENERGY]: 0
    },
    costFactor: 2,
    buildTime: 90
  },
  [BuildingType.CRYSTAL_STORAGE]: {
    type: BuildingType.CRYSTAL_STORAGE,
    baseCost: {
      [ResourceType.METAL]: 1000,
      [ResourceType.CRYSTAL]: 500,
      [ResourceType.DEUTERIUM]: 0,
      [ResourceType.ENERGY]: 0
    },
    costFactor: 2,
    buildTime: 90
  },
  [BuildingType.DEUTERIUM_TANK]: {
    type: BuildingType.DEUTERIUM_TANK,
    baseCost: {
      [ResourceType.METAL]: 1000,
      [ResourceType.CRYSTAL]: 1000,
      [ResourceType.DEUTERIUM]: 0,
      [ResourceType.ENERGY]: 0
    },
    costFactor: 2,
    buildTime: 90
  },
  
  // Defense buildings
  [BuildingType.ROCKET_LAUNCHER]: {
    type: BuildingType.ROCKET_LAUNCHER,
    baseCost: {
      [ResourceType.METAL]: 2000,
      [ResourceType.CRYSTAL]: 0,
      [ResourceType.DEUTERIUM]: 0,
      [ResourceType.ENERGY]: 0
    },
    costFactor: 2,
    buildTime: 75,
    celestialRestriction: CelestialType.PLANET
  },
  [BuildingType.LIGHT_LASER]: {
    type: BuildingType.LIGHT_LASER,
    baseCost: {
      [ResourceType.METAL]: 1500,
      [ResourceType.CRYSTAL]: 500,
      [ResourceType.DEUTERIUM]: 0,
      [ResourceType.ENERGY]: 0
    },
    costFactor: 2,
    buildTime: 75
  },
  [BuildingType.HEAVY_LASER]: {
    type: BuildingType.HEAVY_LASER,
    baseCost: {
      [ResourceType.METAL]: 6000,
      [ResourceType.CRYSTAL]: 2000,
      [ResourceType.DEUTERIUM]: 0,
      [ResourceType.ENERGY]: 0
    },
    costFactor: 2,
    buildTime: 120
  },
  [BuildingType.GAUSS_CANNON]: {
    type: BuildingType.GAUSS_CANNON,
    baseCost: {
      [ResourceType.METAL]: 20000,
      [ResourceType.CRYSTAL]: 15000,
      [ResourceType.DEUTERIUM]: 2000,
      [ResourceType.ENERGY]: 0
    },
    costFactor: 2,
    buildTime: 180
  },
  [BuildingType.ION_CANNON]: {
    type: BuildingType.ION_CANNON,
    baseCost: {
      [ResourceType.METAL]: 2000,
      [ResourceType.CRYSTAL]: 6000,
      [ResourceType.DEUTERIUM]: 0,
      [ResourceType.ENERGY]: 0
    },
    costFactor: 2,
    buildTime: 120
  },
  [BuildingType.PLASMA_TURRET]: {
    type: BuildingType.PLASMA_TURRET,
    baseCost: {
      [ResourceType.METAL]: 50000,
      [ResourceType.CRYSTAL]: 50000,
      [ResourceType.DEUTERIUM]: 30000,
      [ResourceType.ENERGY]: 0
    },
    costFactor: 2,
    buildTime: 240
  },
  
  // Fleet buildings
  [BuildingType.SHIPYARD]: {
    type: BuildingType.SHIPYARD,
    baseCost: {
      [ResourceType.METAL]: 400,
      [ResourceType.CRYSTAL]: 200,
      [ResourceType.DEUTERIUM]: 100,
      [ResourceType.ENERGY]: 0
    },
    costFactor: 2,
    buildTime: 60
  },
  
  // Research
  [BuildingType.RESEARCH_LAB]: {
    type: BuildingType.RESEARCH_LAB,
    baseCost: {
      [ResourceType.METAL]: 200,
      [ResourceType.CRYSTAL]: 400,
      [ResourceType.DEUTERIUM]: 200,
      [ResourceType.ENERGY]: 0
    },
    costFactor: 2,
    buildTime: 60
  }
};

/**
 * Get the cost for a building at a specific level
 */
export function getBuildingCost(buildingType: BuildingType, level: number): {
  [key: string]: number
} {
  const requirements = BUILDING_REQUIREMENTS[buildingType];
  if (!requirements) {
    throw new Error(`Unknown building type: ${buildingType}`);
  }

  const cost: Record<string, number> = {};
  const baseCost = requirements.baseCost;
  const factor = Math.pow(requirements.costFactor, level - 1);

  for (const [resource, amount] of Object.entries(baseCost)) {
    cost[resource] = Math.ceil(amount * factor);
  }

  return cost;
}

/**
 * Get the estimated build time for a building at a specific level
 */
export function getBuildTime(buildingType: BuildingType, level: number): number {
  const requirements = BUILDING_REQUIREMENTS[buildingType];
  if (!requirements) {
    throw new Error(`Unknown building type: ${buildingType}`);
  }

  // Build time increases slightly with level
  return Math.ceil(requirements.buildTime * (1 + (level - 1) * 0.05));
}
