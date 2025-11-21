/**
 * Represents a resource type in the game
 */
export enum ResourceType {
  METAL = 'metal',
  CRYSTAL = 'crystal',
  DEUTERIUM = 'deuterium',
  ENERGY = 'energy'
}

/**
 * Represents quantities of resources
 */
export interface ResourceQuantities {
  [ResourceType.METAL]: number;
  [ResourceType.CRYSTAL]: number;
  [ResourceType.DEUTERIUM]: number;
  [ResourceType.ENERGY]: number;
}

/**
 * Represents storage capacities
 */
export interface ResourceCapacities {
  [ResourceType.METAL]: number;
  [ResourceType.CRYSTAL]: number;
  [ResourceType.DEUTERIUM]: number;
}

/**
 * Represents resource production or consumption per hour
 */
export type ResourceProduction = Partial<ResourceQuantities>;

/**
 * Represents a snapshot of resources at a specific time
 */
export interface ResourceSnapshot {
  quantities: ResourceQuantities;
  capacities: ResourceCapacities;
  production: ResourceProduction;
  timestamp: number;
}
