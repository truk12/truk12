/**
 * Basic usage example for the Auto-Upgrade Manager
 */

import {
  createDefaultConfig,
  createEconomyConfig,
  createMilitaryConfig,
  PlannerRunner,
  GameState,
  BuildingType,
  Logger,
} from '../index';

/**
 * Example 1: Basic setup with default configuration
 */
export function example1BasicSetup(): void {
  console.log('=== Example 1: Basic Setup ===\n');

  // Create configuration
  const config = createDefaultConfig();
  const logger = new Logger('Example');

  // Initialize runner
  const runner = new PlannerRunner(config, logger);

  // Create initial game state
  const gameState: GameState = {
    resources: {
      wood: 2000,
      stone: 1500,
      iron: 800,
      gold: 400,
    },
    buildings: [
      { building: BuildingType.FARM, currentLevel: 1, maxLevel: 30 },
      { building: BuildingType.WORKSHOP, currentLevel: 0, maxLevel: 25 },
      { building: BuildingType.BARRACKS, currentLevel: 0, maxLevel: 25 },
      { building: BuildingType.STABLE, currentLevel: 0, maxLevel: 20 },
      { building: BuildingType.WALL, currentLevel: 0, maxLevel: 30 },
      { building: BuildingType.TOWER, currentLevel: 0, maxLevel: 20 },
    ],
    queue: [],
    lastUpdated: Date.now(),
  };

  // Perform a single update
  runner.performUpdate(gameState);

  console.log('Queue after update:', gameState.queue.length, 'actions');
  console.log('First action:', gameState.queue[0]);
}

/**
 * Example 2: Economy-focused strategy
 */
export function example2EconomyStrategy(): void {
  console.log('\n=== Example 2: Economy Strategy ===\n');

  const config = createEconomyConfig();
  const runner = new PlannerRunner(config);

  const gameState: GameState = {
    resources: {
      wood: 3000,
      stone: 2000,
      iron: 500,
      gold: 300,
    },
    buildings: [
      { building: BuildingType.FARM, currentLevel: 2, maxLevel: 30 },
      { building: BuildingType.WORKSHOP, currentLevel: 1, maxLevel: 25 },
      { building: BuildingType.BARRACKS, currentLevel: 0, maxLevel: 25 },
      { building: BuildingType.STABLE, currentLevel: 0, maxLevel: 20 },
      { building: BuildingType.WALL, currentLevel: 0, maxLevel: 30 },
      { building: BuildingType.TOWER, currentLevel: 0, maxLevel: 20 },
    ],
    queue: [],
    lastUpdated: Date.now(),
  };

  runner.performUpdate(gameState);

  // Economy strategy should prioritize farm and workshop
  const economyUpgrades = gameState.queue.filter(
    (q) =>
      q.building === BuildingType.FARM || q.building === BuildingType.WORKSHOP
  );

  console.log('Economy upgrades queued:', economyUpgrades.length);
  console.log('Config:', runner.getConfig());
}

/**
 * Example 3: Military-focused strategy with custom priorities
 */
export function example3MilitaryStrategy(): void {
  console.log('\n=== Example 3: Military Strategy ===\n');

  const config = createMilitaryConfig();
  const runner = new PlannerRunner(config);

  // Set prerequisites
  const gameState: GameState = {
    resources: {
      wood: 2500,
      stone: 2000,
      iron: 1500,
      gold: 600,
    },
    buildings: [
      { building: BuildingType.FARM, currentLevel: 5, maxLevel: 30 },
      { building: BuildingType.WORKSHOP, currentLevel: 0, maxLevel: 25 },
      { building: BuildingType.BARRACKS, currentLevel: 1, maxLevel: 25 },
      { building: BuildingType.STABLE, currentLevel: 0, maxLevel: 20 },
      { building: BuildingType.WALL, currentLevel: 3, maxLevel: 30 },
      { building: BuildingType.TOWER, currentLevel: 0, maxLevel: 20 },
    ],
    queue: [],
    lastUpdated: Date.now(),
  };

  // Adjust priorities at runtime
  runner.setBuildingPriority(BuildingType.BARRACKS, 100);
  runner.setBuildingPriority(BuildingType.STABLE, 90);

  runner.performUpdate(gameState);

  const militaryUpgrades = gameState.queue.filter(
    (q) =>
      q.building === BuildingType.BARRACKS || q.building === BuildingType.STABLE
  );

  console.log('Military upgrades queued:', militaryUpgrades.length);
}

/**
 * Example 4: Resource thresholds and safeguards
 */
export function example4ResourceThresholds(): void {
  console.log('\n=== Example 4: Resource Thresholds ===\n');

  const config = createDefaultConfig();
  const runner = new PlannerRunner(config);

  // Set strict thresholds
  runner.setResourceThresholds({
    wood: 500,
    stone: 500,
    iron: 300,
    gold: 200,
  });

  // Low resources state
  const lowResourcesState: GameState = {
    resources: {
      wood: 400,
      stone: 450,
      iron: 250,
      gold: 150,
    },
    buildings: [
      { building: BuildingType.FARM, currentLevel: 1, maxLevel: 30 },
      { building: BuildingType.WORKSHOP, currentLevel: 0, maxLevel: 25 },
      { building: BuildingType.BARRACKS, currentLevel: 0, maxLevel: 25 },
      { building: BuildingType.STABLE, currentLevel: 0, maxLevel: 20 },
      { building: BuildingType.WALL, currentLevel: 0, maxLevel: 30 },
      { building: BuildingType.TOWER, currentLevel: 0, maxLevel: 20 },
    ],
    queue: [],
    lastUpdated: Date.now(),
  };

  runner.performUpdate(lowResourcesState);

  console.log(
    'With low resources, actions queued:',
    lowResourcesState.queue.length
  );
  console.log('(Should be 0 due to thresholds)\n');

  // Sufficient resources state
  const sufficientResourcesState: GameState = {
    resources: {
      wood: 600,
      stone: 600,
      iron: 350,
      gold: 250,
    },
    buildings: [
      { building: BuildingType.FARM, currentLevel: 1, maxLevel: 30 },
      { building: BuildingType.WORKSHOP, currentLevel: 0, maxLevel: 25 },
      { building: BuildingType.BARRACKS, currentLevel: 0, maxLevel: 25 },
      { building: BuildingType.STABLE, currentLevel: 0, maxLevel: 20 },
      { building: BuildingType.WALL, currentLevel: 0, maxLevel: 30 },
      { building: BuildingType.TOWER, currentLevel: 0, maxLevel: 20 },
    ],
    queue: [],
    lastUpdated: Date.now(),
  };

  runner.performUpdate(sufficientResourcesState);

  console.log(
    'With sufficient resources, actions queued:',
    sufficientResourcesState.queue.length
  );
  console.log('(Should be > 0)\n');
}

/**
 * Example 5: Pause and resume
 */
export function example5PauseResume(): void {
  console.log('\n=== Example 5: Pause and Resume ===\n');

  const config = createDefaultConfig();
  const runner = new PlannerRunner(config);

  const gameState: GameState = {
    resources: {
      wood: 2000,
      stone: 1500,
      iron: 800,
      gold: 400,
    },
    buildings: [
      { building: BuildingType.FARM, currentLevel: 1, maxLevel: 30 },
      { building: BuildingType.WORKSHOP, currentLevel: 0, maxLevel: 25 },
      { building: BuildingType.BARRACKS, currentLevel: 0, maxLevel: 25 },
      { building: BuildingType.STABLE, currentLevel: 0, maxLevel: 20 },
      { building: BuildingType.WALL, currentLevel: 0, maxLevel: 30 },
      { building: BuildingType.TOWER, currentLevel: 0, maxLevel: 20 },
    ],
    queue: [],
    lastUpdated: Date.now(),
  };

  // Normal update
  runner.performUpdate(gameState);
  const normalQueueCount = gameState.queue.length;
  console.log('Normal update queued:', normalQueueCount, 'actions');

  // Pause
  runner.pause();
  gameState.queue = [];

  runner.performUpdate(gameState);
  console.log('After pause, queued:', gameState.queue.length, 'actions');

  // Resume
  runner.resume();
  runner.performUpdate(gameState);
  console.log('After resume, queued:', gameState.queue.length, 'actions');
}

// Run all examples if this file is executed directly
if (require.main === module) {
  example1BasicSetup();
  example2EconomyStrategy();
  example3MilitaryStrategy();
  example4ResourceThresholds();
  example5PauseResume();
}
