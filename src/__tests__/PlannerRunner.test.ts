import { PlannerRunner } from '../planner/PlannerRunner';
import { createDefaultConfig } from '../config/defaultConfig';
import {
  GameState,
  BuildingType,
  UpgradeStrategy,
  Resources,
} from '../types';
import { Logger } from '../utils/Logger';

describe('PlannerRunner', () => {
  let runner: PlannerRunner;
  let gameState: GameState;
  let logger: Logger;

  beforeEach(() => {
    logger = new Logger('Test');
    logger.setLevel('ERROR');

    const config = createDefaultConfig();
    config.updateInterval = 100; // Short interval for testing
    runner = new PlannerRunner(config, logger);

    gameState = {
      resources: {
        wood: 1000,
        stone: 1000,
        iron: 500,
        gold: 200,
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
  });

  afterEach(() => {
    if (runner.isRunning()) {
      runner.stop();
    }
  });

  describe('Start and Stop', () => {
    it('should start the runner', () => {
      runner.start(gameState);
      expect(runner.isRunning()).toBe(true);
    });

    it('should stop the runner', () => {
      runner.start(gameState);
      runner.stop();
      expect(runner.isRunning()).toBe(false);
    });

    it('should prevent starting twice', () => {
      runner.start(gameState);
      expect(() => runner.start(gameState)).not.toThrow();
      expect(runner.isRunning()).toBe(true);
    });
  });

  describe('Periodic Updates', () => {
    it('should perform updates at configured interval', async () => {
      const config = createDefaultConfig();
      config.updateInterval = 50;
      const timedRunner = new PlannerRunner(config, logger);

      timedRunner.start(gameState);

      // Wait for at least one update cycle
      await new Promise((resolve) => setTimeout(resolve, 150));

      // Should have queued actions
      expect(gameState.queue.length).toBeGreaterThan(0);

      timedRunner.stop();
    });
  });

  describe('Manual Update', () => {
    it('should perform manual update', () => {
      runner.performUpdate(gameState);

      expect(gameState.queue.length).toBeGreaterThan(0);
    });
  });

  describe('Configuration Management', () => {
    it('should update configuration', () => {
      runner.updateConfig({
        strategy: UpgradeStrategy.MILITARY_FIRST,
      });

      const config = runner.getConfig();
      expect(config.strategy).toBe(UpgradeStrategy.MILITARY_FIRST);
    });

    it('should set building priority', () => {
      runner.setBuildingPriority(BuildingType.FARM, 80);

      const controller = runner.getController();
      expect(controller.getBuildingPriority(BuildingType.FARM)).toBe(80);
    });

    it('should set resource thresholds', () => {
      const thresholds: Partial<Resources> = {
        wood: 200,
        gold: 50,
      };

      runner.setResourceThresholds(thresholds);

      const config = runner.getConfig();
      expect(config.resourceThresholds.wood).toBe(200);
      expect(config.resourceThresholds.gold).toBe(50);
    });

    it('should set upgrade strategy', () => {
      runner.setStrategy(UpgradeStrategy.ECONOMY_FIRST);

      const config = runner.getConfig();
      expect(config.strategy).toBe(UpgradeStrategy.ECONOMY_FIRST);
    });
  });

  describe('Pause and Resume', () => {
    it('should pause upgrades', () => {
      runner.pause();

      const config = runner.getConfig();
      expect(config.enabled).toBe(false);
    });

    it('should resume upgrades', () => {
      runner.pause();
      runner.resume();

      const config = runner.getConfig();
      expect(config.enabled).toBe(true);
    });
  });

  describe('Controller Access', () => {
    it('should provide access to underlying controller', () => {
      const controller = runner.getController();

      expect(controller).toBeDefined();
      expect(typeof controller.update).toBe('function');
    });

    it('should allow direct controller manipulation', () => {
      const controller = runner.getController();
      controller.setBuildingPriority(BuildingType.FARM, 100);

      expect(controller.getBuildingPriority(BuildingType.FARM)).toBe(100);
    });
  });

  describe('Error Handling', () => {
    it('should handle errors during update gracefully', () => {
      // Create runner with game state that will cause issues
      runner.performUpdate({} as GameState);

      // Should not throw
      expect(runner.isRunning()).toBe(false);
    });
  });

  describe('Configuration Update with Running Timer', () => {
    it('should restart timer when interval changes', async () => {
      runner.start(gameState);
      expect(runner.isRunning()).toBe(true);

      // Update interval
      runner.updateConfig({
        updateInterval: 100,
      });

      expect(runner.isRunning()).toBe(true);

      runner.stop();
    });
  });
});
