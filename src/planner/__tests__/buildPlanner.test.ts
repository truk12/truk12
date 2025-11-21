import { BuildPlanner, BuildingAction } from '../buildPlanner';
import { BuildingType, CelestialType, CelestialBody, BuildingInfo } from '../../types/buildings';
import { ResourceSnapshot, ResourceType } from '../../types/resources';
import { ActionState } from '../../types/queue';

describe('BuildPlanner', () => {
  let planner: BuildPlanner;

  const mockCelestialPlanet: CelestialBody = {
    id: 'planet-1',
    type: CelestialType.PLANET,
    name: 'Earth',
    coordinates: { galaxy: 1, system: 1, position: 1 }
  };

  const mockCelestialMoon: CelestialBody = {
    id: 'moon-1',
    type: CelestialType.MOON,
    name: 'Moon',
    coordinates: { galaxy: 1, system: 1, position: 1 }
  };

  const createMockResources = (): ResourceSnapshot => ({
    quantities: {
      [ResourceType.METAL]: 100000,
      [ResourceType.CRYSTAL]: 80000,
      [ResourceType.DEUTERIUM]: 60000,
      [ResourceType.ENERGY]: 50000
    },
    capacities: {
      [ResourceType.METAL]: 100000,
      [ResourceType.CRYSTAL]: 80000,
      [ResourceType.DEUTERIUM]: 60000
    },
    production: {
      [ResourceType.METAL]: 100,
      [ResourceType.CRYSTAL]: 80,
      [ResourceType.DEUTERIUM]: 60,
      [ResourceType.ENERGY]: 50
    },
    timestamp: Date.now()
  });

  beforeEach(() => {
    planner = new BuildPlanner({
      maxQueueLength: 10,
      maxConcurrentBuilds: 2,
      allowQueueOverflow: false
    });
  });

  describe('Planning Actions', () => {
    it('should plan building actions for multiple celestial bodies', () => {
      const celestials = [mockCelestialPlanet, mockCelestialMoon];
      const currentBuildings = new Map<string, BuildingInfo[]>();
      currentBuildings.set('planet-1', []);
      currentBuildings.set('moon-1', []);

      const resources = new Map<string, ResourceSnapshot>();
      resources.set('planet-1', createMockResources());
      resources.set('moon-1', createMockResources());

      const targets = new Map<string, Map<BuildingType, number>>();
      targets.set('planet-1', new Map([[BuildingType.METAL_MINE, 5]]));
      targets.set('moon-1', new Map([[BuildingType.METAL_MINE, 3]]));

      const plans = planner.planBuildingActions(celestials, currentBuildings, resources, targets);

      expect(plans.get('planet-1')).toHaveLength(5);
      expect(plans.get('moon-1')).toHaveLength(3);
    });

    it('should not plan buildings above target level', () => {
      const celestials = [mockCelestialPlanet];
      const currentBuildings = new Map<string, BuildingInfo[]>();
      currentBuildings.set('planet-1', [{ type: BuildingType.METAL_MINE, level: 10, celestialId: 'planet-1' }]);

      const resources = new Map<string, ResourceSnapshot>();
      resources.set('planet-1', createMockResources());

      const targets = new Map<string, Map<BuildingType, number>>();
      targets.set('planet-1', new Map([[BuildingType.METAL_MINE, 5]]));

      const plans = planner.planBuildingActions(celestials, currentBuildings, resources, targets);

      expect(plans.get('planet-1')).toHaveLength(0);
    });

    it('should skip buildings that cannot be built on celestial type', () => {
      const celestials = [mockCelestialMoon];
      const currentBuildings = new Map<string, BuildingInfo[]>();
      currentBuildings.set('moon-1', []);

      const resources = new Map<string, ResourceSnapshot>();
      resources.set('moon-1', createMockResources());

      const targets = new Map<string, Map<BuildingType, number>>();
      targets.set('moon-1', new Map([[BuildingType.SOLAR_PLANT, 5]]));

      const plans = planner.planBuildingActions(celestials, currentBuildings, resources, targets);

      expect(plans.get('moon-1')).toHaveLength(0);
    });

    it('should sort actions by priority', () => {
      const celestials = [mockCelestialPlanet];
      const currentBuildings = new Map<string, BuildingInfo[]>();
      currentBuildings.set('planet-1', []);

      const resources = new Map<string, ResourceSnapshot>();
      resources.set('planet-1', createMockResources());

      const targets = new Map<string, Map<BuildingType, number>>();
      const targetMap = new Map<BuildingType, number>();
      targetMap.set(BuildingType.METAL_MINE, 1);
      targetMap.set(BuildingType.METAL_STORAGE, 1);
      targetMap.set(BuildingType.SOLAR_PLANT, 1);
      targets.set('planet-1', targetMap);

      const plans = planner.planBuildingActions(celestials, currentBuildings, resources, targets);
      const actions = plans.get('planet-1') || [];

      // Solar plant should be first (energy production)
      expect(actions[0].buildingType).toBe(BuildingType.SOLAR_PLANT);
    });
  });

  describe('Queue Management', () => {
    it('should enqueue actions successfully', () => {
      const action: BuildingAction = {
        id: 'action-1',
        buildingType: BuildingType.METAL_MINE,
        celestialId: 'planet-1',
        targetLevel: 5,
        requiredResources: { metal: 1000, crystal: 500, deuterium: 0, energy: 0 },
        estimatedDuration: 60,
        priority: 100,
        createdAt: Date.now()
      };

      const result = planner.enqueueAction('planet-1', action);
      expect(result).toBe(true);

      const queue = planner.getQueue('planet-1');
      expect(queue).not.toBeNull();
      expect(queue!.actions).toHaveLength(1);
      expect(queue!.actions[0].state).toBe(ActionState.QUEUED);
    });

    it('should respect max queue length', () => {
      const baseAction: BuildingAction = {
        id: 'action-',
        buildingType: BuildingType.METAL_MINE,
        celestialId: 'planet-1',
        targetLevel: 1,
        requiredResources: { metal: 100, crystal: 50, deuterium: 0, energy: 0 },
        estimatedDuration: 30,
        priority: 50,
        createdAt: Date.now()
      };

      // Enqueue up to max
      for (let i = 0; i < 10; i++) {
        const action = { ...baseAction, id: `action-${i}` };
        const result = planner.enqueueAction('planet-1', action);
        expect(result).toBe(true);
      }

      // Try to exceed limit
      const overflowAction = { ...baseAction, id: 'overflow' };
      const result = planner.enqueueAction('planet-1', overflowAction);
      expect(result).toBe(false);

      const queue = planner.getQueue('planet-1');
      expect(queue!.actions).toHaveLength(10);
    });

    it('should allow overflow when configured', () => {
      planner = new BuildPlanner({
        maxQueueLength: 5,
        allowQueueOverflow: true
      });

      const baseAction: BuildingAction = {
        id: 'action-',
        buildingType: BuildingType.METAL_MINE,
        celestialId: 'planet-1',
        targetLevel: 1,
        requiredResources: { metal: 100, crystal: 50, deuterium: 0, energy: 0 },
        estimatedDuration: 30,
        priority: 50,
        createdAt: Date.now()
      };

      // Enqueue beyond max
      for (let i = 0; i < 10; i++) {
        const action = { ...baseAction, id: `action-${i}` };
        const result = planner.enqueueAction('planet-1', action);
        expect(result).toBe(true);
      }

      const queue = planner.getQueue('planet-1');
      expect(queue!.actions.length).toBeGreaterThan(5);
    });
  });

  describe('Action State Transitions', () => {
    let action: BuildingAction;

    beforeEach(() => {
      action = {
        id: 'action-1',
        buildingType: BuildingType.METAL_MINE,
        celestialId: 'planet-1',
        targetLevel: 5,
        requiredResources: { metal: 1000, crystal: 500, deuterium: 0, energy: 0 },
        estimatedDuration: 60,
        priority: 100,
        createdAt: Date.now()
      };
      planner.enqueueAction('planet-1', action);
    });

    it('should transition from queued to in_progress', () => {
      const result = planner.startAction('planet-1', 'action-1');
      expect(result).toBe(true);

      const queue = planner.getQueue('planet-1');
      const updatedAction = queue!.actions[0];
      expect(updatedAction.state).toBe(ActionState.IN_PROGRESS);
      expect(updatedAction.startedAt).toBeDefined();
    });

    it('should transition from in_progress to completed', () => {
      planner.startAction('planet-1', 'action-1');
      const result = planner.completeAction('planet-1', 'action-1');
      expect(result).toBe(true);

      const queue = planner.getQueue('planet-1');
      const updatedAction = queue!.actions[0];
      expect(updatedAction.state).toBe(ActionState.COMPLETED);
      expect(updatedAction.completedAt).toBeDefined();
      expect(queue!.completedCount).toBe(1);
    });

    it('should transition from in_progress to failed', () => {
      planner.startAction('planet-1', 'action-1');
      const result = planner.failAction('planet-1', 'action-1', 'Insufficient resources');
      expect(result).toBe(true);

      const queue = planner.getQueue('planet-1');
      const updatedAction = queue!.actions[0];
      expect(updatedAction.state).toBe(ActionState.FAILED);
      expect(updatedAction.error).toBe('Insufficient resources');
      expect(queue!.failedCount).toBe(1);
    });

    it('should cancel queued actions', () => {
      const result = planner.cancelAction('planet-1', 'action-1');
      expect(result).toBe(true);

      const queue = planner.getQueue('planet-1');
      const updatedAction = queue!.actions[0];
      expect(updatedAction.state).toBe(ActionState.CANCELLED);
    });

    it('should not allow invalid state transitions', () => {
      planner.startAction('planet-1', 'action-1');
      const result = planner.cancelAction('planet-1', 'action-1');
      expect(result).toBe(false);
    });
  });

  describe('Getting Next Action', () => {
    it('should return next queued action', () => {
      const action1: BuildingAction = {
        id: 'action-1',
        buildingType: BuildingType.METAL_MINE,
        celestialId: 'planet-1',
        targetLevel: 1,
        requiredResources: { metal: 100, crystal: 50, deuterium: 0, energy: 0 },
        estimatedDuration: 30,
        priority: 100,
        createdAt: Date.now()
      };

      planner.enqueueAction('planet-1', action1);
      const next = planner.getNextAction('planet-1');

      expect(next).not.toBeNull();
      expect(next!.id).toBe('action-1');
      expect(next!.state).toBe(ActionState.QUEUED);
    });

    it('should skip in-progress actions', () => {
      const action1: BuildingAction = {
        id: 'action-1',
        buildingType: BuildingType.METAL_MINE,
        celestialId: 'planet-1',
        targetLevel: 1,
        requiredResources: { metal: 100, crystal: 50, deuterium: 0, energy: 0 },
        estimatedDuration: 30,
        priority: 100,
        createdAt: Date.now()
      };

      const action2: BuildingAction = {
        id: 'action-2',
        buildingType: BuildingType.CRYSTAL_MINE,
        celestialId: 'planet-1',
        targetLevel: 1,
        requiredResources: { metal: 100, crystal: 50, deuterium: 0, energy: 0 },
        estimatedDuration: 30,
        priority: 90,
        createdAt: Date.now()
      };

      planner.enqueueAction('planet-1', action1);
      planner.enqueueAction('planet-1', action2);
      planner.startAction('planet-1', 'action-1');

      const next = planner.getNextAction('planet-1');
      expect(next!.id).toBe('action-2');
    });

    it('should return null for empty queue', () => {
      const next = planner.getNextAction('planet-1');
      expect(next).toBeNull();
    });
  });

  describe('Resource Checking', () => {
    it('should check if resources are sufficient', () => {
      const resources = createMockResources();
      const action: BuildingAction = {
        id: 'action-1',
        buildingType: BuildingType.METAL_MINE,
        celestialId: 'planet-1',
        targetLevel: 5,
        requiredResources: { metal: 50000, crystal: 40000, deuterium: 30000, energy: 0 },
        estimatedDuration: 60,
        priority: 100,
        createdAt: Date.now()
      };

      const canAfford = planner.canAffordAction(action, resources);
      expect(canAfford).toBe(true);
    });

    it('should reject action if resources insufficient', () => {
      const resources = createMockResources();
      const action: BuildingAction = {
        id: 'action-1',
        buildingType: BuildingType.METAL_MINE,
        celestialId: 'planet-1',
        targetLevel: 5,
        requiredResources: { metal: 200000, crystal: 40000, deuterium: 30000, energy: 0 },
        estimatedDuration: 60,
        priority: 100,
        createdAt: Date.now()
      };

      const canAfford = planner.canAffordAction(action, resources);
      expect(canAfford).toBe(false);
    });

    it('should estimate resource availability time', () => {
      const resources = createMockResources();
      const action: BuildingAction = {
        id: 'action-1',
        buildingType: BuildingType.METAL_MINE,
        celestialId: 'planet-1',
        targetLevel: 5,
        requiredResources: { metal: 150000, crystal: 80000, deuterium: 60000, energy: 0 },
        estimatedDuration: 60,
        priority: 100,
        createdAt: Date.now()
      };

      const timeSeconds = planner.estimateResourceAvailability(action, resources);
      expect(timeSeconds).toBeGreaterThan(0);
      expect(Number.isFinite(timeSeconds)).toBe(true);
    });
  });

  describe('Clearing Completed Actions', () => {
    it('should remove completed actions from queue', () => {
      const action1: BuildingAction = {
        id: 'action-1',
        buildingType: BuildingType.METAL_MINE,
        celestialId: 'planet-1',
        targetLevel: 1,
        requiredResources: { metal: 100, crystal: 50, deuterium: 0, energy: 0 },
        estimatedDuration: 30,
        priority: 100,
        createdAt: Date.now()
      };

      const action2: BuildingAction = {
        id: 'action-2',
        buildingType: BuildingType.CRYSTAL_MINE,
        celestialId: 'planet-1',
        targetLevel: 1,
        requiredResources: { metal: 100, crystal: 50, deuterium: 0, energy: 0 },
        estimatedDuration: 30,
        priority: 90,
        createdAt: Date.now()
      };

      planner.enqueueAction('planet-1', action1);
      planner.enqueueAction('planet-1', action2);

      planner.startAction('planet-1', 'action-1');
      planner.completeAction('planet-1', 'action-1');

      const cleared = planner.clearCompletedActions('planet-1');
      expect(cleared).toBe(1);

      const queue = planner.getQueue('planet-1');
      expect(queue!.actions).toHaveLength(1);
      expect(queue!.actions[0].id).toBe('action-2');
    });
  });

  describe('Queue Statistics', () => {
    it('should provide queue statistics', () => {
      const action1: BuildingAction = {
        id: 'action-1',
        buildingType: BuildingType.METAL_MINE,
        celestialId: 'planet-1',
        targetLevel: 1,
        requiredResources: { metal: 100, crystal: 50, deuterium: 0, energy: 0 },
        estimatedDuration: 30,
        priority: 100,
        createdAt: Date.now()
      };

      const action2: BuildingAction = {
        id: 'action-2',
        buildingType: BuildingType.CRYSTAL_MINE,
        celestialId: 'planet-1',
        targetLevel: 1,
        requiredResources: { metal: 100, crystal: 50, deuterium: 0, energy: 0 },
        estimatedDuration: 30,
        priority: 90,
        createdAt: Date.now()
      };

      planner.enqueueAction('planet-1', action1);
      planner.enqueueAction('planet-1', action2);

      planner.startAction('planet-1', 'action-1');
      planner.completeAction('planet-1', 'action-1');

      const stats = planner.getQueueStats();
      expect(stats.totalQueues).toBe(1);
      expect(stats.totalActions).toBe(2);
      expect(stats.queued).toBe(1);
      expect(stats.inProgress).toBe(0);
      expect(stats.totalCompleted).toBe(1);
    });
  });
});
