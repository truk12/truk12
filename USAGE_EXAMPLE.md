# Build Planner Usage Examples

## Example 1: Basic Planning and Queueing

```typescript
import {
  BuildPlanner,
  BuildingType,
  CelestialType,
  ResourceType,
  ActionState
} from './src/index';

// Initialize planner
const planner = new BuildPlanner({
  maxQueueLength: 20,
  maxConcurrentBuilds: 3,
  allowQueueOverflow: false
});

// Define your celestial bodies
const celestials = [
  {
    id: 'home-planet',
    type: CelestialType.PLANET,
    name: 'Home',
    coordinates: { galaxy: 1, system: 1, position: 1 }
  },
  {
    id: 'moon',
    type: CelestialType.MOON,
    name: 'Moon',
    coordinates: { galaxy: 1, system: 1, position: 1 }
  }
];

// Current building state
const currentBuildings = new Map([
  ['home-planet', [
    { type: BuildingType.METAL_MINE, level: 5, celestialId: 'home-planet' },
    { type: BuildingType.CRYSTAL_MINE, level: 3, celestialId: 'home-planet' },
    { type: BuildingType.SOLAR_PLANT, level: 2, celestialId: 'home-planet' }
  ]],
  ['moon', [
    { type: BuildingType.METAL_MINE, level: 3, celestialId: 'moon' }
  ]]
]);

// Current resource snapshot
const resourceSnapshots = new Map([
  ['home-planet', {
    quantities: {
      [ResourceType.METAL]: 500000,
      [ResourceType.CRYSTAL]: 400000,
      [ResourceType.DEUTERIUM]: 300000,
      [ResourceType.ENERGY]: 100000
    },
    capacities: {
      [ResourceType.METAL]: 1000000,
      [ResourceType.CRYSTAL]: 800000,
      [ResourceType.DEUTERIUM]: 600000
    },
    production: {
      [ResourceType.METAL]: 500,
      [ResourceType.CRYSTAL]: 400,
      [ResourceType.DEUTERIUM]: 300,
      [ResourceType.ENERGY]: 200
    },
    timestamp: Date.now()
  }],
  ['moon', {
    quantities: {
      [ResourceType.METAL]: 200000,
      [ResourceType.CRYSTAL]: 150000,
      [ResourceType.DEUTERIUM]: 100000,
      [ResourceType.ENERGY]: 50000
    },
    capacities: {
      [ResourceType.METAL]: 500000,
      [ResourceType.CRYSTAL]: 400000,
      [ResourceType.DEUTERIUM]: 300000
    },
    production: {
      [ResourceType.METAL]: 200,
      [ResourceType.CRYSTAL]: 150,
      [ResourceType.DEUTERIUM]: 100,
      [ResourceType.ENERGY]: 50
    },
    timestamp: Date.now()
  }]
]);

// Define what you want to build
const targetLevels = new Map([
  ['home-planet', new Map([
    [BuildingType.METAL_MINE, 10],
    [BuildingType.CRYSTAL_MINE, 8],
    [BuildingType.SOLAR_PLANT, 5],
    [BuildingType.METAL_STORAGE, 3]
  ])],
  ['moon', new Map([
    [BuildingType.METAL_MINE, 5],
    [BuildingType.CRYSTAL_MINE, 4]
  ])]
]);

// Plan optimal building sequence
const plans = planner.planBuildingActions(
  celestials,
  currentBuildings,
  resourceSnapshots,
  targetLevels
);

console.log('Build Plans:');
for (const [celestialId, actions] of plans) {
  console.log(`\n${celestialId}: ${actions.length} actions`);
  for (const action of actions.slice(0, 3)) {
    console.log(`  - ${action.buildingType} to level ${action.targetLevel} (priority: ${action.priority})`);
  }
}

// Enqueue all planned actions
let totalQueued = 0;
for (const [celestialId, actions] of plans) {
  for (const action of actions) {
    if (planner.enqueueAction(celestialId, action)) {
      totalQueued++;
    } else {
      console.log(`Failed to queue action for ${celestialId}`);
      break;
    }
  }
}

console.log(`\nQueued ${totalQueued} actions total`);
```

## Example 2: Execute Queue with Resource Checking

```typescript
// Simulate the execution loop
function executeQueue(planner, resourceMap) {
  for (const [celestialId, resourceSnapshot] of resourceMap) {
    console.log(`\n=== ${celestialId} ===`);
    
    const nextAction = planner.getNextAction(celestialId);
    if (!nextAction) {
      console.log('No queued actions');
      continue;
    }

    // Check if we can afford it right now
    if (!planner.canAffordAction(nextAction, resourceSnapshot)) {
      const timeToReady = planner.estimateResourceAvailability(nextAction, resourceSnapshot);
      const hoursNeeded = timeToReady / 3600;
      console.log(`${nextAction.buildingType}: Need to wait ${hoursNeeded.toFixed(1)} hours`);
      continue;
    }

    // Start building
    console.log(`Starting: ${nextAction.buildingType} to level ${nextAction.targetLevel}`);
    planner.startAction(celestialId, nextAction.id);

    // Simulate time passing and completion
    setTimeout(() => {
      planner.completeAction(celestialId, nextAction.id);
      console.log(`Completed: ${nextAction.buildingType}`);
    }, nextAction.estimatedDuration * 1000);
  }
}

executeQueue(planner, resourceSnapshots);
```

## Example 3: Queue Management and Monitoring

```typescript
// Get all queues status
function printQueueStatus(planner) {
  const stats = planner.getQueueStats();
  
  console.log('\n=== Queue Statistics ===');
  console.log(`Total Queues: ${stats.totalQueues}`);
  console.log(`Total Actions: ${stats.totalActions}`);
  console.log(`Queued: ${stats.queued}`);
  console.log(`In Progress: ${stats.inProgress}`);
  console.log(`Completed: ${stats.totalCompleted}`);
  console.log(`Failed: ${stats.totalFailed}`);

  // Detailed view per celestial
  for (const queue of planner.getAllQueues()) {
    console.log(`\n${queue.celestialId}:`);
    console.log(`  Actions: ${queue.actions.length}`);
    console.log(`  Completed: ${queue.completedCount}`);
    console.log(`  Failed: ${queue.failedCount}`);
    
    // Show next queued action
    const next = queue.actions.find(a => a.state === ActionState.QUEUED);
    if (next) {
      console.log(`  Next: ${next.buildingType} to level ${next.targetLevel}`);
    }
  }
}

printQueueStatus(planner);

// Clean up completed actions
for (const queue of planner.getAllQueues()) {
  const removed = planner.clearCompletedActions(queue.celestialId);
  if (removed > 0) {
    console.log(`Cleared ${removed} completed actions from ${queue.celestialId}`);
  }
}
```

## Example 4: Handle Build Failures and Retries

```typescript
function handleBuildFailure(planner, celestialId, actionId, error) {
  console.log(`Build failed for ${actionId}: ${error}`);
  
  // Mark as failed
  planner.failAction(celestialId, actionId, error);
  
  // Get queue for retry logic
  const queue = planner.getQueue(celestialId);
  if (!queue) return;

  const failedAction = queue.actions.find(a => a.id === actionId);
  if (!failedAction) return;

  console.log(`Failed action: ${failedAction.buildingType}`);
  console.log(`State: ${failedAction.state}`);
  if (failedAction.error) {
    console.log(`Error: ${failedAction.error}`);
  }

  // You might want to:
  // 1. Retry from queue
  // 2. Skip and move to next
  // 3. Cancel dependent builds
  // 4. Alert administrator
}

// Example failure scenario
handleBuildFailure(planner, 'home-planet', 'action-1', 'Insufficient energy');
```

## Example 5: Dynamic Queue Adjustment

```typescript
function reprioritizeQueue(planner, celestialId, emergencyBuilding) {
  const queue = planner.getQueue(celestialId);
  if (!queue || queue.actions.length === 0) return;

  // Find emergency building in queue
  const emergencyIndex = queue.actions.findIndex(
    a => a.buildingType === emergencyBuilding && a.state === ActionState.QUEUED
  );

  if (emergencyIndex === -1) {
    console.log(`${emergencyBuilding} not found in queue`);
    return;
  }

  // Move to front
  const emergency = queue.actions.splice(emergencyIndex, 1)[0];
  emergency.priority = 99999; // Make it highest priority
  queue.actions.unshift(emergency);

  console.log(`Prioritized ${emergencyBuilding} to front of queue`);
}

// Usage: urgent defense needed
reprioritizeQueue(planner, 'home-planet', BuildingType.LIGHT_LASER);
```

## Example 6: Integration with Automation Runner

```typescript
class BuildAutomationRunner {
  constructor(planner, updateInterval = 5000) {
    this.planner = planner;
    this.updateInterval = updateInterval;
    this.isRunning = false;
  }

  start() {
    this.isRunning = true;
    this.executionLoop();
  }

  stop() {
    this.isRunning = false;
  }

  private executionLoop() {
    if (!this.isRunning) return;

    // Check all queues
    for (const queue of this.planner.getAllQueues()) {
      this.processQueue(queue.celestialId);
    }

    // Schedule next check
    setTimeout(() => this.executionLoop(), this.updateInterval);
  }

  private processQueue(celestialId) {
    const nextAction = this.planner.getNextAction(celestialId);
    if (!nextAction) return;

    // Check if we have enough resources
    const resources = this.getResourceSnapshot(celestialId);
    if (!this.planner.canAffordAction(nextAction, resources)) {
      const waitTime = this.planner.estimateResourceAvailability(nextAction, resources);
      console.log(`[${celestialId}] Waiting ${(waitTime / 3600).toFixed(1)} hours for resources`);
      return;
    }

    // Start the build
    this.planner.startAction(celestialId, nextAction.id);
    console.log(`[${celestialId}] Building ${nextAction.buildingType} to level ${nextAction.targetLevel}`);

    // Schedule completion (in real scenario, this would be based on actual game state)
    setTimeout(() => {
      this.planner.completeAction(celestialId, nextAction.id);
      console.log(`[${celestialId}] Completed ${nextAction.buildingType}`);
    }, nextAction.estimatedDuration * 1000);
  }

  private getResourceSnapshot(celestialId) {
    // In real implementation, fetch from game API
    return {
      quantities: { metal: 100000, crystal: 80000, deuterium: 60000, energy: 50000 },
      capacities: { metal: 500000, crystal: 400000, deuterium: 300000 },
      production: { metal: 500, crystal: 400, deuterium: 300, energy: 200 },
      timestamp: Date.now()
    };
  }
}

// Usage
const runner = new BuildAutomationRunner(planner, 5000); // Check every 5 seconds
runner.start();

// Later...
runner.stop();
```

## Key Takeaways

1. **Planning** is separate from execution - plan what to build, then execute
2. **Heuristics** automatically prioritize buildings based on game state
3. **Resource checking** prevents impossible builds
4. **Multiple queues** support multi-planet automation
5. **Queue management** provides full lifecycle control
6. **Statistics** enable monitoring and debugging

## Integration Points

The module provides these interfaces for an automation runner:

- `planBuildingActions()` - Initial planning
- `enqueueAction()` - Add to build queue
- `getNextAction()` - Get current build
- `canAffordAction()` - Check feasibility
- `estimateResourceAvailability()` - Calculate wait time
- `startAction()` / `completeAction()` / `failAction()` - Lifecycle management
- `getQueueStats()` - Monitoring
