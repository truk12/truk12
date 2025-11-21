import { UpgradeController } from '../controller/UpgradeController';
import { createDefaultConfig } from '../config/defaultConfig';
import {
  GameState,
  BuildingType,
  UpgradeStrategy,
} from '../types';
import { Logger } from '../utils/Logger';

describe('UpgradeController', () => {
  let controller: UpgradeController;
  let gameState: GameState;
  let logger: Logger;

  beforeEach(() => {
    logger = new Logger('Test');
    logger.setLevel('ERROR');

    const config = createDefaultConfig();
    controller = new UpgradeController(config, logger);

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

  describe('Basic Upgrade Queueing', () => {
    it('should queue an upgrade for a valid building', () => {
      const results = controller.update(gameState);

      expect(results.length).toBeGreaterThan(0);
      const farmUpgrade = results.find((r) => r.building === BuildingType.FARM);
      expect(farmUpgrade).toBeDefined();
      expect(farmUpgrade!.success).toBe(true);
      expect(farmUpgrade!.building).toBe(BuildingType.FARM);
      expect(farmUpgrade!.targetLevel).toBe(2);
    });

    it('should not queue upgrade when resources are insufficient', () => {
      // Lower the thresholds so we can check insufficient resources independently
      controller.setResourceThresholds({
        wood: 0,
        stone: 0,
        iron: 0,
        gold: 0,
      });

      // Set Farm building's resources to insufficient for upgrade
      // Farm level 1->2 requires 110 wood, 55 stone, 0 iron, 11 gold
      gameState.resources.wood = 100;
      gameState.resources.stone = 50;
      gameState.resources.iron = 500;
      gameState.resources.gold = 200;

      const results = controller.update(gameState);

      const farmUpgrade = results.find((r) => r.building === BuildingType.FARM);
      expect(farmUpgrade).toBeDefined();
      expect(farmUpgrade!.success).toBe(false);
      expect(farmUpgrade!.reason).toContain('Insufficient resources');
    });

    it('should not queue upgrade when paused', () => {
      controller.pause();
      const results = controller.update(gameState);

      expect(results).toHaveLength(0);
    });

    it('should queue upgrade when resumed', () => {
      controller.pause();
      controller.resume();
      const results = controller.update(gameState);

      expect(results.length).toBeGreaterThan(0);
      const successfulUpgrades = results.filter((r) => r.success);
      expect(successfulUpgrades.length).toBeGreaterThan(0);
    });
  });

  describe('Prerequisite Handling', () => {
    it('should respect prerequisites when upgrading', () => {
      const results = controller.update(gameState);

      // Farm should upgrade (no prerequisites)
      const farmUpgrade = results.find((r) => r.building === BuildingType.FARM);
      expect(farmUpgrade).toBeDefined();
      expect(farmUpgrade!.success).toBe(true);
      expect(farmUpgrade!.building).toBe(BuildingType.FARM);
      expect(farmUpgrade!.targetLevel).toBe(2);

      // Workshop requires Farm level 3, so it should fail in first round
      const workshopUpgrades = results.filter(
        (r) => r.building === BuildingType.WORKSHOP && r.success
      );
      expect(workshopUpgrades.length).toBe(0);
    });

    it('should queue upgrade after prerequisites are met', () => {
      // Upgrade farm to level 3
      gameState.buildings[0]!.currentLevel = 3;
      const results = controller.update(gameState);

      // Now workshop should be considered
      const workshopUpgrades = results.filter(
        (r) => r.building === BuildingType.WORKSHOP && r.success
      );
      expect(workshopUpgrades.length).toBeGreaterThan(0);
      expect(workshopUpgrades[0]!.success).toBe(true);
      expect(workshopUpgrades[0]!.building).toBe(BuildingType.WORKSHOP);
    });
  });

  describe('Duplicate Action Prevention', () => {
    it('should not queue duplicate upgrades', () => {
      // Queue an upgrade
      const results1 = controller.update(gameState);
      const farmUpgrade1 = results1.find(
        (r) => r.building === BuildingType.FARM && r.success
      );
      expect(farmUpgrade1).toBeDefined();
      expect(farmUpgrade1!.success).toBe(true);

      // Try to update again without changes
      const results2 = controller.update(gameState);

      // Should not queue same upgrade again
      const farmUpgrades = results2.filter(
        (r) => r.building === BuildingType.FARM && r.targetLevel === 2
      );
      expect(farmUpgrades[0]).toBeDefined();
      expect(farmUpgrades[0]!.reason).toContain('already queued');
    });
  });

  describe('Resource Thresholds', () => {
    it('should pause when resources dip below thresholds', () => {
      controller.setResourceThresholds({
        wood: 500,
        stone: 500,
        iron: 300,
        gold: 150,
      });

      gameState.resources = {
        wood: 400,
        stone: 500,
        iron: 300,
        gold: 150,
      };

      const results = controller.update(gameState);

      // Should not queue any upgrades
      expect(results).toHaveLength(0);
    });

    it('should resume when resources exceed thresholds', () => {
      controller.setResourceThresholds({
        wood: 500,
        stone: 500,
        iron: 300,
        gold: 150,
      });

      gameState.resources = {
        wood: 600,
        stone: 600,
        iron: 350,
        gold: 200,
      };

      const results = controller.update(gameState);

      // Should queue upgrades
      const successfulUpgrades = results.filter((r) => r.success);
      expect(successfulUpgrades.length).toBeGreaterThan(0);
    });
  });

  describe('Strategy Configuration', () => {
    it('should respect economy-first strategy', () => {
      const economyConfig = createDefaultConfig();
      economyConfig.strategy = UpgradeStrategy.ECONOMY_FIRST;
      economyConfig.buildingPriorities.set(BuildingType.FARM, 100);
      economyConfig.buildingPriorities.set(BuildingType.BARRACKS, 10);

      const economyController = new UpgradeController(economyConfig, logger);
      const results = economyController.update(gameState);

      // Farm should be prioritized with successful upgrade
      const farmUpgrade = results.find(
        (r) => r.building === BuildingType.FARM && r.success
      );
      expect(farmUpgrade).toBeDefined();
      expect(farmUpgrade!.building).toBe(BuildingType.FARM);
    });

    it('should allow changing strategy at runtime', () => {
      controller.updateConfig({
        strategy: UpgradeStrategy.MILITARY_FIRST,
      });

      const config = controller.getConfig();
      expect(config.strategy).toBe(UpgradeStrategy.MILITARY_FIRST);
    });
  });

  describe('Configuration Hooks', () => {
    it('should allow setting per-building priorities', () => {
      controller.setBuildingPriority(BuildingType.FARM, 30);
      const priority = controller.getBuildingPriority(BuildingType.FARM);
      expect(priority).toBe(30);
    });

    it('should clamp priority values', () => {
      controller.setBuildingPriority(BuildingType.FARM, 150);
      const priority = controller.getBuildingPriority(BuildingType.FARM);
      expect(priority).toBe(100);

      controller.setBuildingPriority(BuildingType.FARM, -10);
      const negativePriority = controller.getBuildingPriority(BuildingType.FARM);
      expect(negativePriority).toBe(0);
    });

    it('should allow updating resource thresholds', () => {
      controller.setResourceThresholds({
        wood: 250,
        gold: 100,
      });

      const config = controller.getConfig();
      expect(config.resourceThresholds.wood).toBe(250);
      expect(config.resourceThresholds.gold).toBe(100);
    });
  });

  describe('Max Actions Per Round', () => {
    it('should respect max actions per round limit', () => {
      const config = createDefaultConfig();
      config.maxActionsPerRound = 1;
      const limitedController = new UpgradeController(config, logger);

      // Set all buildings to be upgradeable
      gameState.buildings.forEach((b) => {
        b.currentLevel = 0;
      });

      const results = limitedController.update(gameState);

      // Should only queue 1 action even though multiple are available
      const successCount = results.filter((r) => r.success).length;
      expect(successCount).toBeLessThanOrEqual(1);
    });
  });

  describe('Max Level Handling', () => {
    it('should not queue upgrade for building at max level', () => {
      gameState.buildings[0]!.currentLevel = 30; // Farm max level

      const results = controller.update(gameState);

      const farmUpgrades = results.filter((r) => r.building === BuildingType.FARM);
      expect(farmUpgrades).toHaveLength(0);
    });
  });

  describe('Logging', () => {
    it('should log results when configured', () => {
      const config = createDefaultConfig();
      config.logResults = true;

      const loggerWithSpy = new Logger('Test');
      const infoSpy = jest.spyOn(loggerWithSpy, 'info');

      const loggingController = new UpgradeController(config, loggerWithSpy);
      loggingController.update(gameState);

      expect(infoSpy).toHaveBeenCalled();
      infoSpy.mockRestore();
    });

    it('should not log results when disabled', () => {
      const config = createDefaultConfig();
      config.logResults = false;

      const loggerWithSpy = new Logger('Test');
      loggerWithSpy.setLevel('DEBUG');
      const infoSpy = jest.spyOn(loggerWithSpy, 'info');

      const loggingController = new UpgradeController(config, loggerWithSpy);
      loggingController.update(gameState);

      // Should only have the debug message, not the results log
      const resultCallCount = infoSpy.mock.calls.filter((call) =>
        call[0]!.includes('completed')
      ).length;
      expect(resultCallCount).toBe(0);
      infoSpy.mockRestore();
    });
  });
});
