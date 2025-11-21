// Export all public types
export * from './types';

// Export controller
export { UpgradeController } from './controller/UpgradeController';

// Export planner runner
export { PlannerRunner } from './planner/PlannerRunner';

// Export configuration factories
export {
  createDefaultConfig,
  createEconomyConfig,
  createMilitaryConfig,
  createDefenseConfig,
} from './config/defaultConfig';

// Export building configs
export { default as BUILDING_CONFIGS } from './config/buildingConfigs';

// Export utilities
export { Logger } from './utils/Logger';
export {
  validateUpgradePrerequisites,
  getMissingPrerequisites,
} from './utils/PrerequisiteValidator';
export { calculateUpgradeStrategy, getRecommendedStrategy } from './utils/StrategyCalculator';
