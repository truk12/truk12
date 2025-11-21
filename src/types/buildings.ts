import { ResourceQuantities, ResourceProduction } from './resources';

/**
 * Represents a building type
 */
export enum BuildingType {
  // Economy buildings
  METAL_MINE = 'metal_mine',
  CRYSTAL_MINE = 'crystal_mine',
  DEUTERIUM_SYNTHESIZER = 'deuterium_synthesizer',
  SOLAR_PLANT = 'solar_plant',
  FUSION_REACTOR = 'fusion_reactor',
  
  // Storage buildings
  METAL_STORAGE = 'metal_storage',
  CRYSTAL_STORAGE = 'crystal_storage',
  DEUTERIUM_TANK = 'deuterium_tank',
  
  // Defense buildings
  ROCKET_LAUNCHER = 'rocket_launcher',
  LIGHT_LASER = 'light_laser',
  HEAVY_LASER = 'heavy_laser',
  GAUSS_CANNON = 'gauss_cannon',
  ION_CANNON = 'ion_cannon',
  PLASMA_TURRET = 'plasma_turret',
  
  // Fleet buildings
  SHIPYARD = 'shipyard',
  
  // Research
  RESEARCH_LAB = 'research_lab'
}

/**
 * Represents celestial body type
 */
export enum CelestialType {
  PLANET = 'planet',
  MOON = 'moon'
}

/**
 * Represents a celestial body (planet or moon)
 */
export interface CelestialBody {
  id: string;
  type: CelestialType;
  name: string;
  coordinates: {
    galaxy: number;
    system: number;
    position: number;
  };
}

/**
 * Represents building information
 */
export interface BuildingInfo {
  type: BuildingType;
  level: number;
  celestialId: string;
}

/**
 * Building construction cost and requirements
 */
export interface BuildingRequirements {
  type: BuildingType;
  baseCost: ResourceQuantities;
  costFactor: number; // Cost multiplier per level
  buildTime: number; // Base build time in seconds
  energyProduction?: number; // For energy-producing buildings
  resourceProduction?: ResourceProduction; // For resource-producing buildings
  requiredLevel?: { [key in BuildingType]?: number }; // Building dependencies
  celestialRestriction?: CelestialType; // Can only be built on planet or moon
}

/**
 * Represents a building action
 */
export interface BuildingAction {
  id: string;
  buildingType: BuildingType;
  celestialId: string;
  targetLevel: number;
  requiredResources: ResourceQuantities;
  estimatedDuration: number; // in seconds
  priority: number; // Higher priority = build sooner
  createdAt: number;
}
