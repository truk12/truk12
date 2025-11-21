# Auto-Upgrade Manager for Game Controller

A comprehensive upgrade management system that automatically manages building upgrades in a game with resource management, strategic planning, and configurable safeguards.

## Features

### Core Capabilities

- **Automatic Upgrade Planning**: Iterates over all building types, assesses current levels, and queues upgrades
- **Strategic Prioritization**: Supports multiple upgrade strategies (Balanced, Economy-First, Military-First, Defense-First)
- **Prerequisite Management**: Enforces building upgrade prerequisites and validates dependencies
- **Duplicate Prevention**: Avoids queuing duplicate upgrade actions already in the queue
- **Resource Safeguards**: Pauses upgrades when resources dip below configurable thresholds
- **Comprehensive Logging**: Detailed logging of upgrade decisions and results

### Configuration Hooks

- **Per-Building Priorities**: Adjust upgrade priority for individual buildings (0-100 scale)
- **Resource Thresholds**: Set minimum resource requirements before upgrades proceed
- **Strategy Selection**: Choose upgrade strategy based on game needs
- **Update Interval**: Control how frequently the upgrade controller checks for upgrade opportunities
- **Max Actions**: Limit how many upgrades can be queued per cycle

### Building Types

- **Farm** (Economy) - Primary resource production
- **Workshop** (Economy) - Advanced resource generation
- **Barracks** (Military) - Military unit training
- **Stable** (Military) - Mounted unit training
- **Wall** (Defense) - Defensive structure
- **Tower** (Defense) - Advanced defensive structure

## Quick Start

### Installation

```bash
npm install
```

### Basic Usage

```typescript
import {
  createDefaultConfig,
  PlannerRunner,
  BuildingType,
  UpgradeStrategy,
} from './src/index';

// Create default configuration
const config = createDefaultConfig();

// Initialize the planner runner
const runner = new PlannerRunner(config);

// Define game state
const gameState = {
  resources: { wood: 1000, stone: 1000, iron: 500, gold: 200 },
  buildings: [
    { building: BuildingType.FARM, currentLevel: 1, maxLevel: 30 },
    { building: BuildingType.BARRACKS, currentLevel: 0, maxLevel: 25 },
    // ... other buildings
  ],
  queue: [],
  lastUpdated: Date.now(),
};

// Start the upgrade planner
runner.start(gameState);

// ... game loop continues ...

// Stop when needed
runner.stop();
```

## Configuration

### Default Configuration

```typescript
import { createDefaultConfig } from './src/config/defaultConfig';

const config = createDefaultConfig();
// {
//   enabled: true,
//   strategy: 'balanced',
//   buildingPriorities: Map of building types to priorities,
//   resourceThresholds: { wood: 100, stone: 100, iron: 50, gold: 20 },
//   maxActionsPerRound: 3,
//   updateInterval: 5000,
//   logResults: true
// }
```

### Strategy Presets

Four pre-configured strategies are available:

```typescript
import {
  createDefaultConfig,
  createEconomyConfig,
  createMilitaryConfig,
  createDefenseConfig,
} from './src/config/defaultConfig';

// Economy-focused: prioritizes farms and workshops
const economyConfig = createEconomyConfig();

// Military-focused: prioritizes barracks and stables
const militaryConfig = createMilitaryConfig();

// Defense-focused: prioritizes walls and towers
const defenseConfig = createDefenseConfig();
```

## Runtime Configuration

### Setting Building Priorities

```typescript
runner.setBuildingPriority(BuildingType.FARM, 80);
runner.setBuildingPriority(BuildingType.BARRACKS, 70);
```

### Setting Resource Thresholds

```typescript
runner.setResourceThresholds({
  wood: 200,
  stone: 150,
  iron: 100,
  gold: 50,
});
```

### Changing Upgrade Strategy

```typescript
runner.setStrategy(UpgradeStrategy.MILITARY_FIRST);
```

### Pause and Resume

```typescript
// Pause all upgrades
runner.pause();

// Resume upgrades
runner.resume();
```

### Updating Configuration

```typescript
runner.updateConfig({
  maxActionsPerRound: 2,
  updateInterval: 10000,
  strategy: UpgradeStrategy.ECONOMY_FIRST,
});
```

## Upgrade Prerequisites

The system validates prerequisites before queuing upgrades:

- **Workshop**: Requires Farm level 3
- **Barracks**: Requires Farm level 5
- **Stable**: Requires Barracks level 5
- **Wall**: Requires Farm level 2
- **Tower**: Requires Wall level 10 AND Barracks level 8

## Architecture

### Components

- **UpgradeController**: Core logic for assessing buildings and queuing upgrades
- **PlannerRunner**: Orchestrates the controller with periodic updates
- **PrerequisiteValidator**: Validates upgrade prerequisites
- **StrategyCalculator**: Calculates priority adjustments based on strategy

### Data Flow

1. **Assessment**: Controller iterates over all buildings
2. **Validation**: Checks prerequisites, resources, and duplicate actions
3. **Prioritization**: Sorts buildings by priority based on strategy
4. **Queueing**: Creates upgrade actions and adds to game queue
5. **Logging**: Records results if enabled

## API Reference

### UpgradeController

```typescript
class UpgradeController {
  update(gameState: GameState): UpgradeResult[]
  updateConfig(config: Partial<UpgradeControllerConfig>): void
  setBuildingPriority(building: BuildingType, priority: number): void
  getBuildingPriority(building: BuildingType): number
  setResourceThresholds(thresholds: Partial<Resources>): void
  pause(): void
  resume(): void
  getConfig(): UpgradeControllerConfig
}
```

### PlannerRunner

```typescript
class PlannerRunner {
  start(gameState: GameState): void
  stop(): void
  performUpdate(gameState: GameState): void
  isRunning(): boolean
  updateConfig(config: Partial<UpgradeControllerConfig>): void
  setStrategy(strategy: UpgradeStrategy): void
  setBuildingPriority(building: BuildingType, priority: number): void
  setResourceThresholds(thresholds: Partial<Resources>): void
  pause(): void
  resume(): void
  getConfig(): UpgradeControllerConfig
  getController(): UpgradeController
}
```

## Testing

Run the test suite:

```bash
npm test
```

Run tests in watch mode:

```bash
npm test -- --watch
```

Generate coverage report:

```bash
npm test -- --coverage
```

## Building

Compile TypeScript to JavaScript:

```bash
npm run build
```

The compiled output is in the `dist/` directory.

## Logging

The system uses a comprehensive logger that can be configured:

```typescript
import { Logger } from './src/utils/Logger';

const logger = new Logger('MyModule');
logger.setLevel('DEBUG'); // DEBUG, INFO, WARN, ERROR
logger.info('Information message');
logger.debug('Debug message');
logger.warn('Warning message');
logger.error('Error message', error);
```

## Cost Escalation

Upgrade costs increase exponentially with each level:

- Level 1: Base cost
- Level 2: Base cost × 1.1^1
- Level 3: Base cost × 1.1^2
- And so on...

Time requirements also scale with level (30 seconds × multiplier).

## Example: Custom Strategy

```typescript
import {
  createDefaultConfig,
  PlannerRunner,
  BuildingType,
  UpgradeStrategy,
} from './src/index';

const config = createDefaultConfig();
config.strategy = UpgradeStrategy.BALANCED;

// Custom priorities
config.buildingPriorities.set(BuildingType.FARM, 90);
config.buildingPriorities.set(BuildingType.BARRACKS, 60);
config.buildingPriorities.set(BuildingType.WALL, 50);

// Strict resource safeguards
config.resourceThresholds = {
  wood: 300,
  stone: 300,
  iron: 200,
  gold: 100,
};

const runner = new PlannerRunner(config);
runner.start(gameState);
```

## License

MIT
