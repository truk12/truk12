/**
 * Build Planner Module
 * 
 * Provides comprehensive building queue management and heuristics for optimal resource allocation
 * in game automation scenarios.
 */

export { BuildPlanner, BuildingAction } from './planner/buildPlanner';
export { BuildingHeuristics } from './planner/heuristics';
export { getBuildingCost, getBuildTime, BUILDING_REQUIREMENTS } from './data/buildingRequirements';

export type { ResourceSnapshot, ResourceQuantities, ResourceCapacities, ResourceProduction } from './types/resources';
export { ResourceType } from './types/resources';

export type { 
  BuildingInfo, 
  CelestialBody, 
  BuildingRequirements 
} from './types/buildings';
export { BuildingType, CelestialType } from './types/buildings';

export type { QueuedAction, BuildQueue, QueueConfig } from './types/queue';
export { ActionState } from './types/queue';
