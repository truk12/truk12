import { UpgradeController } from '../controller/UpgradeController';
import { Logger } from '../utils/Logger';
import {
  GameState,
  UpgradeControllerConfig,
  UpgradeStrategy,
  BuildingType,
  Resources,
} from '../types';

/**
 * PlannerRunner orchestrates the upgrade planning and execution
 */
export class PlannerRunner {
  private controller: UpgradeController;
  private logger: Logger;
  private updateTimer: ReturnType<typeof setInterval> | null = null;
  private running: boolean = false;

  constructor(config: UpgradeControllerConfig, logger?: Logger) {
    this.logger = logger || new Logger('PlannerRunner');
    this.controller = new UpgradeController(config, this.logger);
  }

  /**
   * Start the planner runner with periodic updates
   */
  public start(gameState: GameState): void {
    if (this.running) {
      this.logger.warn('PlannerRunner is already running');
      return;
    }

    this.running = true;
    this.logger.info('PlannerRunner started');

    const config = this.controller.getConfig();
    this.updateTimer = setInterval(() => {
      this.performUpdate(gameState);
    }, config.updateInterval);

    // Perform initial update
    this.performUpdate(gameState);
  }

  /**
   * Stop the planner runner
   */
  public stop(): void {
    if (this.updateTimer) {
      clearInterval(this.updateTimer);
      this.updateTimer = null;
    }
    this.running = false;
    this.logger.info('PlannerRunner stopped');
  }

  /**
   * Perform a single update cycle
   */
  public performUpdate(gameState: GameState): void {
    try {
      const results = this.controller.update(gameState);
      if (results.length > 0) {
        this.logger.debug(`Update completed with ${results.length} results`);
      }
    } catch (error) {
      this.logger.error('Error during update cycle', error);
    }
  }

  /**
   * Check if the runner is currently running
   */
  public isRunning(): boolean {
    return this.running;
  }

  /**
   * Get the underlying controller
   */
  public getController(): UpgradeController {
    return this.controller;
  }

  /**
   * Update configuration
   */
  public updateConfig(newConfig: Partial<UpgradeControllerConfig>): void {
    this.controller.updateConfig(newConfig);

    // Restart timer if interval changed
    if (newConfig.updateInterval && this.running) {
      if (this.updateTimer) {
        clearInterval(this.updateTimer);
      }
      const config = this.controller.getConfig();
      this.updateTimer = setInterval(() => {
        this.performUpdate({} as GameState);
      }, config.updateInterval);
    }
  }

  /**
   * Set upgrade strategy
   */
  public setStrategy(strategy: UpgradeStrategy): void {
    this.updateConfig({ strategy });
  }

  /**
   * Set building priority
   */
  public setBuildingPriority(building: BuildingType, priority: number): void {
    this.controller.setBuildingPriority(building, priority);
  }

  /**
   * Set resource thresholds
   */
  public setResourceThresholds(thresholds: Partial<Resources>): void {
    this.controller.setResourceThresholds(thresholds);
  }

  /**
   * Pause upgrades
   */
  public pause(): void {
    this.controller.pause();
  }

  /**
   * Resume upgrades
   */
  public resume(): void {
    this.controller.resume();
  }

  /**
   * Get current configuration
   */
  public getConfig(): UpgradeControllerConfig {
    return this.controller.getConfig();
  }
}
