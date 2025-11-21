import { randomUUID } from 'crypto';
import { BuildingType, BuildingInfo, CelestialBody } from '../types/buildings';
import { ResourceSnapshot, ResourceType } from '../types/resources';
import { QueuedAction, ActionState, BuildQueue, QueueConfig } from '../types/queue';
import { BUILDING_REQUIREMENTS, getBuildingCost, getBuildTime } from '../data/buildingRequirements';
import { BuildingHeuristics } from './heuristics';

/**
 * Main build planner that manages resource allocation and building queue
 */
export class BuildPlanner {
  private queues: Map<string, BuildQueue> = new Map();
  private config: QueueConfig;

  constructor(config: Partial<QueueConfig> = {}) {
    this.config = {
      maxQueueLength: config.maxQueueLength ?? 50,
      maxConcurrentBuilds: config.maxConcurrentBuilds ?? 5,
      allowQueueOverflow: config.allowQueueOverflow ?? false
    };
  }

  /**
   * Plan optimal building actions based on current resource state
   */
  planBuildingActions(
    celestialBodies: CelestialBody[],
    currentBuildings: Map<string, BuildingInfo[]>,
    resourceSnapshots: Map<string, ResourceSnapshot>,
    targetBuildings: Map<string, Map<BuildingType, number>>
  ): Map<string, BuildingAction[]> {
    const plannedActions = new Map<string, BuildingAction[]>();

    for (const celestial of celestialBodies) {
      const actions: BuildingAction[] = [];
      const buildings = currentBuildings.get(celestial.id) || [];
      const resources = resourceSnapshots.get(celestial.id);
      const targets = targetBuildings.get(celestial.id);

      if (!resources || !targets) {
        continue;
      }

      // Determine what needs to be built
      for (const [buildingType, targetLevel] of targets) {
        const currentBuilding = buildings.find(b => b.type === buildingType);
        const currentLevel = currentBuilding?.level || 0;

        if (currentLevel >= targetLevel) {
          continue;
        }

        // Create action for each level up to target
        for (let level = currentLevel + 1; level <= targetLevel; level++) {
          const action = this.createBuildingAction(buildingType, level, celestial, resources);
          if (action) {
            actions.push(action);
          }
        }
      }

      // Sort actions by priority
      actions.sort((a, b) => b.priority - a.priority);
      plannedActions.set(celestial.id, actions);
    }

    return plannedActions;
  }

  /**
   * Create a single building action
   */
  private createBuildingAction(
    buildingType: BuildingType,
    targetLevel: number,
    celestialBody: CelestialBody,
    resources: ResourceSnapshot
  ): BuildingAction | null {
    // Check if building can be built on this celestial body
    if (!BuildingHeuristics.canBuildOnCelestial(buildingType, celestialBody.type)) {
      return null;
    }

    const cost = getBuildingCost(buildingType, targetLevel);
    const buildTime = getBuildTime(buildingType, targetLevel);

    // Convert cost to ResourceQuantities
    const requiredResources: any = {
      [ResourceType.METAL]: 0,
      [ResourceType.CRYSTAL]: 0,
      [ResourceType.DEUTERIUM]: 0,
      [ResourceType.ENERGY]: 0
    };

    for (const [resource, amount] of Object.entries(cost)) {
      const resourceType = resource as ResourceType;
      if (resourceType in ResourceType) {
        requiredResources[resourceType] = amount;
      }
    }

    const priority = BuildingHeuristics.getQueuePriorities(
      buildingType,
      targetLevel - 1,
      targetLevel,
      resources,
      celestialBody
    );

    return {
      id: randomUUID(),
      buildingType,
      celestialId: celestialBody.id,
      targetLevel,
      requiredResources,
      estimatedDuration: buildTime,
      priority,
      createdAt: Date.now()
    };
  }

  /**
   * Enqueue a building action for the automation runner
   */
  enqueueAction(celestialId: string, action: BuildingAction): boolean {
    let queue = this.queues.get(celestialId);
    if (!queue) {
      queue = {
        celestialId,
        actions: [],
        completedCount: 0,
        failedCount: 0,
        lastUpdated: Date.now()
      };
      this.queues.set(celestialId, queue);
    }

    // Check queue length
    if (queue.actions.length >= this.config.maxQueueLength) {
      if (!this.config.allowQueueOverflow) {
        return false;
      }
    }

    const queuedAction: QueuedAction = {
      ...action,
      requiredResources: action.requiredResources as any,
      state: ActionState.QUEUED
    };

    queue.actions.push(queuedAction);
    queue.lastUpdated = Date.now();
    return true;
  }

  /**
   * Get the next action to execute from a queue
   */
  getNextAction(celestialId: string): QueuedAction | null {
    const queue = this.queues.get(celestialId);
    if (!queue || queue.actions.length === 0) {
      return null;
    }

    // Find first queued action (not in progress or completed)
    const nextAction = queue.actions.find(a => a.state === ActionState.QUEUED);
    return nextAction || null;
  }

  /**
   * Mark an action as started
   */
  startAction(celestialId: string, actionId: string): boolean {
    const queue = this.queues.get(celestialId);
    if (!queue) {
      return false;
    }

    const action = queue.actions.find(a => a.id === actionId);
    if (!action) {
      return false;
    }

    if (action.state !== ActionState.QUEUED) {
      return false;
    }

    action.state = ActionState.IN_PROGRESS;
    action.startedAt = Date.now();
    queue.lastUpdated = Date.now();
    return true;
  }

  /**
   * Mark an action as completed
   */
  completeAction(celestialId: string, actionId: string): boolean {
    const queue = this.queues.get(celestialId);
    if (!queue) {
      return false;
    }

    const action = queue.actions.find(a => a.id === actionId);
    if (!action) {
      return false;
    }

    if (action.state !== ActionState.IN_PROGRESS) {
      return false;
    }

    action.state = ActionState.COMPLETED;
    action.completedAt = Date.now();
    queue.completedCount++;
    queue.lastUpdated = Date.now();
    return true;
  }

  /**
   * Mark an action as failed
   */
  failAction(celestialId: string, actionId: string, error: string): boolean {
    const queue = this.queues.get(celestialId);
    if (!queue) {
      return false;
    }

    const action = queue.actions.find(a => a.id === actionId);
    if (!action) {
      return false;
    }

    action.state = ActionState.FAILED;
    action.error = error;
    queue.failedCount++;
    queue.lastUpdated = Date.now();
    return true;
  }

  /**
   * Cancel a queued action
   */
  cancelAction(celestialId: string, actionId: string): boolean {
    const queue = this.queues.get(celestialId);
    if (!queue) {
      return false;
    }

    const action = queue.actions.find(a => a.id === actionId);
    if (!action) {
      return false;
    }

    if (action.state !== ActionState.QUEUED) {
      return false;
    }

    action.state = ActionState.CANCELLED;
    queue.lastUpdated = Date.now();
    return true;
  }

  /**
   * Get all queued actions for a celestial body
   */
  getQueue(celestialId: string): BuildQueue | null {
    return this.queues.get(celestialId) || null;
  }

  /**
   * Get all queues
   */
  getAllQueues(): BuildQueue[] {
    return Array.from(this.queues.values());
  }

  /**
   * Clear completed and failed actions from a queue
   */
  clearCompletedActions(celestialId: string): number {
    const queue = this.queues.get(celestialId);
    if (!queue) {
      return 0;
    }

    const initialLength = queue.actions.length;
    queue.actions = queue.actions.filter(
      a => a.state !== ActionState.COMPLETED && a.state !== ActionState.CANCELLED
    );
    queue.lastUpdated = Date.now();
    return initialLength - queue.actions.length;
  }

  /**
   * Check if resources are sufficient for an action
   */
  canAffordAction(action: BuildingAction, resources: ResourceSnapshot): boolean {
    for (const [resourceType, required] of Object.entries(action.requiredResources)) {
      const current = resources.quantities[resourceType as ResourceType] || 0;
      if (current < required) {
        return false;
      }
    }
    return true;
  }

  /**
   * Estimate when resources will be available for an action
   */
  estimateResourceAvailability(
    action: BuildingAction,
    resources: ResourceSnapshot
  ): number {
    return BuildingHeuristics.estimateResourceGatherTime(
      action.requiredResources,
      resources.quantities as any,
      resources.production as any
    );
  }

  /**
   * Get queue statistics
   */
  getQueueStats(celestialId?: string) {
    const queues = celestialId
      ? this.queues.has(celestialId)
        ? [this.queues.get(celestialId)!]
        : []
      : Array.from(this.queues.values());

    return {
      totalQueues: queues.length,
      totalActions: queues.reduce((sum, q) => sum + q.actions.length, 0),
      totalCompleted: queues.reduce((sum, q) => sum + q.completedCount, 0),
      totalFailed: queues.reduce((sum, q) => sum + q.failedCount, 0),
      inProgress: queues.reduce(
        (sum, q) => sum + q.actions.filter(a => a.state === ActionState.IN_PROGRESS).length,
        0
      ),
      queued: queues.reduce(
        (sum, q) => sum + q.actions.filter(a => a.state === ActionState.QUEUED).length,
        0
      )
    };
  }
}

export interface BuildingAction {
  id: string;
  buildingType: BuildingType;
  celestialId: string;
  targetLevel: number;
  requiredResources: Record<string, number>;
  estimatedDuration: number;
  priority: number;
  createdAt: number;
}
