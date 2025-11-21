/**
 * Core type definitions for the game controller system
 */

export enum BuildingType {
  FARM = 'farm',
  BARRACKS = 'barracks',
  WALL = 'wall',
  WORKSHOP = 'workshop',
  STABLE = 'stable',
  TOWER = 'tower',
}

export enum ResourceType {
  WOOD = 'wood',
  STONE = 'stone',
  IRON = 'iron',
  GOLD = 'gold',
}

export interface BuildingLevel {
  building: BuildingType;
  currentLevel: number;
  maxLevel: number;
}

export interface Resources {
  wood: number;
  stone: number;
  iron: number;
  gold: number;
}

export interface UpgradeCost {
  level: number;
  wood: number;
  stone: number;
  iron: number;
  gold: number;
  time: number; // in seconds
}

export interface UpgradePrerequisite {
  building: BuildingType;
  minLevel: number;
}

export interface BuildingConfig {
  type: BuildingType;
  maxLevel: number;
  upgradeCosts: UpgradeCost[];
  prerequisites?: UpgradePrerequisite[];
  category: 'economy' | 'military' | 'defense';
  priority: number; // Higher = more important (0-100)
}

export interface Action {
  id: string;
  type: 'upgrade';
  building: BuildingType;
  targetLevel: number;
  status: 'pending' | 'running' | 'completed' | 'cancelled';
  createdAt: number;
  startedAt?: number;
  completedAt?: number;
  cost: Resources;
}

export interface GameState {
  resources: Resources;
  buildings: BuildingLevel[];
  queue: Action[];
  lastUpdated: number;
}

export enum UpgradeStrategy {
  BALANCED = 'balanced',
  ECONOMY_FIRST = 'economy_first',
  MILITARY_FIRST = 'military_first',
  DEFENSE_FIRST = 'defense_first',
}

export interface UpgradeControllerConfig {
  enabled: boolean;
  strategy: UpgradeStrategy;
  buildingPriorities: Map<BuildingType, number>;
  resourceThresholds: Resources;
  maxActionsPerRound: number;
  updateInterval: number; // in milliseconds
  logResults: boolean;
}

export interface UpgradeResult {
  success: boolean;
  building: BuildingType;
  targetLevel: number;
  actionId?: string;
  reason?: string;
  timestamp: number;
}
