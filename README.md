# Build Planner Logic Module

A comprehensive planning and queue management system for game building automation. This module consumes resource snapshots and determines optimal building/structure actions, implementing heuristics for placement decisions, priority rules, and queue management.

## Features

### 1. Resource Snapshot Consumption
- Tracks current resource quantities and production rates
- Manages storage capacities for different resource types
- Supports multiple celestial bodies (planets and moons)

### 2. Building Decision Heuristics
- **Economy Building Priority**: Prioritizes resource production based on level and storage utilization
- **Storage Building Priority**: Automatically upscales storage when capacity is critical
- **Defense Building Priority**: Manages defensive structure expansion
- **Energy Production**: Prioritizes energy generation which is critical for all operations
- **Celestial Type Restrictions**: Enforces location-specific building requirements

### 3. Queue Management
- Unlimited queuing with configurable overflow behavior
- Full action lifecycle management (queued → in_progress → completed/failed/cancelled)
- Independent queues per celestial body
- Statistics tracking and queue cleanup capabilities

### 4. Resource Availability Estimation
- Calculates estimated time to gather required resources
- Checks immediate affordability
- Plans builds based on production rates

## Architecture

### Type System
- **ResourceType**: METAL, CRYSTAL, DEUTERIUM, ENERGY
- **BuildingType**: 18+ building types across multiple categories
- **CelestialType**: PLANET, MOON
- **ActionState**: QUEUED, IN_PROGRESS, COMPLETED, FAILED, CANCELLED

### Core Components

#### BuildPlanner
Main orchestrator for the planning system:
```typescript
const planner = new BuildPlanner({
  maxQueueLength: 50,
  maxConcurrentBuilds: 5,
  allowQueueOverflow: false
});
```

#### BuildingHeuristics
Static utility class providing decision algorithms:
- Priority score calculation
- Resource availability estimation
- Building placement validation

#### Building Requirements Database
Pre-configured costs and properties for all building types:
- Base costs and exponential scaling factors
- Build times and energy requirements
- Resource production rates
- Building dependencies and restrictions

## Usage Example

### 1. Plan Building Actions

```typescript
import { BuildPlanner, BuildingType, CelestialType } from './index';

const planner = new BuildPlanner();

// Define celestial bodies
const celestials = [
  {
    id: 'planet-1',
    type: CelestialType.PLANET,
    name: 'Home',
    coordinates: { galaxy: 1, system: 1, position: 1 }
  }
];

// Define current state
const currentBuildings = new Map([
  ['planet-1', [
    { type: BuildingType.METAL_MINE, level: 5, celestialId: 'planet-1' }
  ]]
]);

// Define target levels
const targets = new Map([
  ['planet-1', new Map([
    [BuildingType.METAL_MINE, 10],
    [BuildingType.SOLAR_PLANT, 5]
  ])]
]);

// Get resource snapshot
const resources = new Map([
  ['planet-1', {
    quantities: { metal: 100000, crystal: 80000, deuterium: 60000, energy: 50000 },
    capacities: { metal: 100000, crystal: 80000, deuterium: 60000 },
    production: { metal: 100, crystal: 80, deuterium: 60, energy: 50 },
    timestamp: Date.now()
  }]
]);

// Plan actions
const plans = planner.planBuildingActions(
  celestials,
  currentBuildings,
  resources,
  targets
);

// Get planned actions for a specific celestial
const actions = plans.get('planet-1');
console.log(`Planned ${actions.length} building actions`);
```

### 2. Enqueue and Execute Actions

```typescript
// Enqueue all planned actions
for (const action of actions) {
  const success = planner.enqueueAction('planet-1', action);
  if (!success) {
    console.log('Queue is full');
  }
}

// Get the next action to execute
const nextAction = planner.getNextAction('planet-1');

if (nextAction) {
  // Start the action
  planner.startAction('planet-1', nextAction.id);
  
  // After build completes
  planner.completeAction('planet-1', nextAction.id);
  
  // Or if it fails
  planner.failAction('planet-1', nextAction.id, 'Insufficient energy');
}

// Get next action after completion
const following = planner.getNextAction('planet-1');
```

### 3. Check Resource Availability

```typescript
const resources = new Map(/* ... */);
const celestialResources = resources.get('planet-1');

// Check if we can afford the action right now
const canBuild = planner.canAffordAction(nextAction, celestialResources);

if (!canBuild) {
  // Estimate when we'll have enough resources
  const timeSeconds = planner.estimateResourceAvailability(nextAction, celestialResources);
  const hours = timeSeconds / 3600;
  console.log(`Ready in ${hours.toFixed(1)} hours`);
}
```

### 4. Queue Management

```typescript
// Get queue info
const queue = planner.getQueue('planet-1');
console.log(`Queue has ${queue.actions.length} actions`);
console.log(`Completed: ${queue.completedCount}`);
console.log(`Failed: ${queue.failedCount}`);

// Clean up completed/cancelled actions
const removed = planner.clearCompletedActions('planet-1');
console.log(`Cleaned up ${removed} actions`);

// Get all queue statistics
const stats = planner.getQueueStats();
console.log(`Total queued actions: ${stats.queued}`);
console.log(`In progress: ${stats.inProgress}`);
console.log(`Total completed: ${stats.totalCompleted}`);
```

## Building Types

### Economy Buildings
- Metal Mine
- Crystal Mine
- Deuterium Synthesizer
- Solar Plant
- Fusion Reactor

### Storage Buildings
- Metal Storage
- Crystal Storage
- Deuterium Tank

### Defense Buildings
- Rocket Launcher
- Light Laser
- Heavy Laser
- Gauss Cannon
- Ion Cannon
- Plasma Turret

### Support Buildings
- Shipyard
- Research Lab

## Heuristics Overview

### Economy Priority
- Weights level exponentially (lower levels get higher priority)
- Boosts energy production buildings
- Considers storage utilization
- Factors in resource availability

### Storage Priority
- Triggers based on storage utilization thresholds
- Critical at >90% utilization
- Moderate at >70% utilization
- Low at lower utilizations

### Defense Priority
- Base priority for all defense buildings
- Slight boost for lower levels
- Allows for defensive fortification

## Configuration Options

```typescript
interface QueueConfig {
  maxQueueLength: number;           // Maximum actions per queue (default: 50)
  maxConcurrentBuilds: number;      // Max simultaneous builds (default: 5)
  allowQueueOverflow: boolean;      // Allow exceeding max length (default: false)
}
```

## Integration with Automation Runner

The module is designed to work seamlessly with an automation runner:

1. **Planning Phase**: Use `planBuildingActions()` to determine what to build
2. **Queueing Phase**: Use `enqueueAction()` to add to build queue
3. **Execution Phase**: Use `getNextAction()` to get current build
4. **Lifecycle Management**: Use `startAction()`, `completeAction()`, `failAction()`
5. **Monitoring**: Use `getQueueStats()` for real-time monitoring

## Testing

The module includes comprehensive test coverage:

- **Heuristics Tests** (50+ cases): Priority calculations, resource estimation, placement validation
- **Build Planner Tests** (30+ cases): Queue management, state transitions, statistics
- **Building Requirements Tests** (20+ cases): Cost calculations, build times
- **Integration Tests** (15+ cases): End-to-end workflows

Run tests with:
```bash
npm test
```

## API Reference

### BuildPlanner

#### Methods
- `planBuildingActions()`: Create optimal building plan
- `enqueueAction()`: Add action to queue
- `getNextAction()`: Get next queued action
- `startAction()`: Mark action as in-progress
- `completeAction()`: Mark action as completed
- `failAction()`: Mark action as failed
- `cancelAction()`: Cancel a queued action
- `getQueue()`: Retrieve queue for celestial
- `getAllQueues()`: Get all queues
- `clearCompletedActions()`: Clean up finished actions
- `canAffordAction()`: Check immediate affordability
- `estimateResourceAvailability()`: Time until resources ready
- `getQueueStats()`: Get overall statistics

### BuildingHeuristics

#### Static Methods
- `getEconomyBuildingPriority()`: Priority score for production
- `getStorageBuildingPriority()`: Priority score for storage
- `getDefenseBuildingPriority()`: Priority score for defense
- `getQueuePriorities()`: Combined priority score
- `calculateStorageUtilization()`: Current storage percentage
- `estimateResourceGatherTime()`: Time to gather resources
- `canBuildOnCelestial()`: Validate building placement

## License

ISC
