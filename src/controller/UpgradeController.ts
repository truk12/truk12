import { Logger } from '../utils/Logger';
import { validateUpgradePrerequisites } from '../utils/PrerequisiteValidator';
import { calculateUpgradeStrategy } from '../utils/StrategyCalculator';
import BUILDING_CONFIGS from '../config/buildingConfigs';
import {
  GameState,
  BuildingType,
  UpgradeControllerConfig,
  UpgradeResult,
  Action,
  Resources,
  BuildingLevel,
} from '../types';

/**
 * UpgradeController manages the automatic upgrade process for buildings.
 * It assesses current building levels, determines upgrade priority based on strategy,
 * and queues upgrade actions while respecting prerequisites and resource constraints.
 */
export class UpgradeController {
  private config: UpgradeControllerConfig;
  private logger: Logger;
  private lastUpgradeTime: Map<BuildingType, number> = new Map();

  constructor(config: UpgradeControllerConfig, logger?: Logger) {
    this.config = config;
    this.logger = logger || new Logger('UpgradeController');
  }

  /**
   * Main update method - assesses buildings and queues upgrades
   */
  public update(gameState: GameState): UpgradeResult[] {
    const results: UpgradeResult[] = [];

    if (!this.config.enabled) {
      this.logger.debug('Upgrade controller is disabled');
      return results;
    }

    this.logger.info(
      `Update cycle started. Resources: ${JSON.stringify(gameState.resources)}`
    );

    // Check if we should pause due to low resources
    if (!this.canProceedWithUpgrades(gameState.resources)) {
      this.logger.warn(
        'Pausing upgrades: resources below configured thresholds'
      );
      return results;
    }

    // Get buildings sorted by upgrade priority
    const prioritizedBuildings = this.getPrioritizedBuildings(gameState);

    // Calculate how many upgrades we can queue this round
    const remainingCapacity = this.config.maxActionsPerRound;
    let actionsQueued = 0;

    for (const building of prioritizedBuildings) {
      if (actionsQueued >= remainingCapacity) {
        this.logger.debug(`Reached max actions per round: ${remainingCapacity}`);
        break;
      }

      const result = this.processBuilding(building, gameState);
      if (result) {
        results.push(result);
        if (result.success) {
          actionsQueued++;
        }
      }
    }

    if (this.config.logResults) {
      this.logger.info(
        `Update cycle completed. Queued ${actionsQueued} upgrades. Results: ${JSON.stringify(results)}`
      );
    }

    return results;
  }

  /**
   * Process a single building to determine if it should be upgraded
   */
  private processBuilding(
    building: BuildingLevel,
    gameState: GameState
  ): UpgradeResult | null {
    const config = BUILDING_CONFIGS[building.building];
    if (!config) {
      this.logger.warn(`No config found for building: ${building.building}`);
      return {
        success: false,
        building: building.building,
        targetLevel: building.currentLevel,
        reason: 'No configuration found',
        timestamp: Date.now(),
      };
    }

    // Check if already at max level
    if (building.currentLevel >= config.maxLevel) {
      return null;
    }

    const targetLevel = building.currentLevel + 1;
    const upgradeCost = config.upgradeCosts[targetLevel - 1];

    if (!upgradeCost) {
      return {
        success: false,
        building: building.building,
        targetLevel,
        reason: 'Invalid upgrade level',
        timestamp: Date.now(),
      };
    }

    // Check prerequisites
    const prerequisitesMet = validateUpgradePrerequisites(
      building.building,
      targetLevel,
      gameState.buildings
    );

    if (!prerequisitesMet.valid) {
      return {
        success: false,
        building: building.building,
        targetLevel,
        reason: `Prerequisites not met: ${prerequisitesMet.reason}`,
        timestamp: Date.now(),
      };
    }

    // Check if already queued to avoid duplicates
    if (this.isActionQueuedForBuilding(building.building, targetLevel, gameState)) {
      return {
        success: false,
        building: building.building,
        targetLevel,
        reason: 'Upgrade already queued',
        timestamp: Date.now(),
      };
    }

    // Check if we have sufficient resources
    if (!this.hasEnoughResources(upgradeCost, gameState.resources)) {
      return {
        success: false,
        building: building.building,
        targetLevel,
        reason: 'Insufficient resources',
        timestamp: Date.now(),
      };
    }

    // Queue the upgrade action
    const action = this.createUpgradeAction(
      building.building,
      targetLevel,
      upgradeCost
    );
    gameState.queue.push(action);

    return {
      success: true,
      building: building.building,
      targetLevel,
      actionId: action.id,
      timestamp: Date.now(),
    };
  }

  /**
   * Get buildings sorted by upgrade priority based on configured strategy
   */
  private getPrioritizedBuildings(gameState: GameState): BuildingLevel[] {
    const buildings = [...gameState.buildings];

    buildings.sort((a, b) => {
      const priorityA = this.config.buildingPriorities.get(a.building) ?? 50;
      const priorityB = this.config.buildingPriorities.get(b.building) ?? 50;

      // Adjust priority based on strategy
      const adjustedPriorityA = this.adjustPriorityByStrategy(
        a.building,
        priorityA
      );
      const adjustedPriorityB = this.adjustPriorityByStrategy(
        b.building,
        priorityB
      );

      return adjustedPriorityB - adjustedPriorityA;
    });

    return buildings;
  }

  /**
   * Adjust building priority based on upgrade strategy
   */
  private adjustPriorityByStrategy(
    building: BuildingType,
    basePriority: number
  ): number {
    const config = BUILDING_CONFIGS[building];
    if (!config) {
      return basePriority;
    }

    const strategicBoost = calculateUpgradeStrategy(
      config.category,
      this.config.strategy
    );

    return basePriority + strategicBoost;
  }

  /**
   * Check if we can proceed with upgrades based on resource thresholds
   */
  private canProceedWithUpgrades(resources: Resources): boolean {
    return (
      resources.wood >= this.config.resourceThresholds.wood &&
      resources.stone >= this.config.resourceThresholds.stone &&
      resources.iron >= this.config.resourceThresholds.iron &&
      resources.gold >= this.config.resourceThresholds.gold
    );
  }

  /**
   * Check if we have enough resources for an upgrade
   */
  private hasEnoughResources(cost: Resources, available: Resources): boolean {
    return (
      available.wood >= cost.wood &&
      available.stone >= cost.stone &&
      available.iron >= cost.iron &&
      available.gold >= cost.gold
    );
  }

  /**
   * Check if an upgrade is already in the queue to avoid duplicates
   */
  private isActionQueuedForBuilding(
    building: BuildingType,
    level: number,
    gameState: GameState
  ): boolean {
    return gameState.queue.some(
      (action) =>
        action.building === building &&
        action.targetLevel === level &&
        action.status !== 'cancelled' &&
        action.status !== 'completed'
    );
  }

  /**
   * Create a new upgrade action
   */
  private createUpgradeAction(
    building: BuildingType,
    targetLevel: number,
    cost: Resources
  ): Action {
    const id = this.generateActionId();
    return {
      id,
      type: 'upgrade',
      building,
      targetLevel,
      status: 'pending',
      createdAt: Date.now(),
      cost,
    };
  }

  /**
   * Generate a unique action ID
   */
  private generateActionId(): string {
    return `upgrade-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
  }

  /**
   * Update controller configuration
   */
  public updateConfig(newConfig: Partial<UpgradeControllerConfig>): void {
    this.config = { ...this.config, ...newConfig };
    this.logger.info(`Configuration updated: ${JSON.stringify(newConfig)}`);
  }

  /**
   * Get current configuration
   */
  public getConfig(): UpgradeControllerConfig {
    return { ...this.config };
  }

  /**
   * Set priority for a specific building
   */
  public setBuildingPriority(building: BuildingType, priority: number): void {
    this.config.buildingPriorities.set(building, Math.max(0, Math.min(100, priority)));
    this.logger.info(
      `Priority set for ${building}: ${priority}`
    );
  }

  /**
   * Get priority for a specific building
   */
  public getBuildingPriority(building: BuildingType): number {
    return this.config.buildingPriorities.get(building) ?? 50;
  }

  /**
   * Set resource thresholds
   */
  public setResourceThresholds(thresholds: Partial<Resources>): void {
    this.config.resourceThresholds = {
      ...this.config.resourceThresholds,
      ...thresholds,
    };
    this.logger.info(`Resource thresholds updated: ${JSON.stringify(thresholds)}`);
  }

  /**
   * Pause upgrades
   */
  public pause(): void {
    this.config.enabled = false;
    this.logger.info('Upgrade controller paused');
  }

  /**
   * Resume upgrades
   */
  public resume(): void {
    this.config.enabled = true;
    this.logger.info('Upgrade controller resumed');
  }
}
