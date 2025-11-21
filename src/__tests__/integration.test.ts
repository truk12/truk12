import { BuildPlanner } from '../planner/buildPlanner';
import { BuildingType, CelestialType, CelestialBody } from '../types/buildings';
import { ResourceSnapshot, ResourceType } from '../types/resources';
import { ActionState } from '../types/queue';

describe('Build Planner Integration Tests', () => {
  let planner: BuildPlanner;

  const mockPlanets: CelestialBody[] = [
    {
      id: 'planet-1',
      type: CelestialType.PLANET,
      name: 'Home Planet',
      coordinates: { galaxy: 1, system: 1, position: 1 }
    },
    {
      id: 'moon-1',
      type: CelestialType.MOON,
      name: 'Home Moon',
      coordinates: { galaxy: 1, system: 1, position: 1 }
    }
  ];

  const createMockResourceState = (): Map<string, ResourceSnapshot> => {
    const resources = new Map<string, ResourceSnapshot>();
    
    for (const celestial of mockPlanets) {
      resources.set(celestial.id, {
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
      });
    }

    return resources;
  };

  beforeEach(() => {
    planner = new BuildPlanner({
      maxQueueLength: 20,
      maxConcurrentBuilds: 3,
      allowQueueOverflow: false
    });
  });

  describe('Complete Build Queue Workflow', () => {
    it('should plan, queue, and execute building actions sequentially', () => {
      const currentBuildings = new Map<string, any[]>();
      currentBuildings.set('planet-1', []);
      currentBuildings.set('moon-1', []);

      const resources = createMockResourceState();

      const targets = new Map<string, Map<BuildingType, number>>();
      const planetTargets = new Map<BuildingType, number>();
      planetTargets.set(BuildingType.METAL_MINE, 3);
      planetTargets.set(BuildingType.SOLAR_PLANT, 2);
      targets.set('planet-1', planetTargets);

      const moonTargets = new Map<BuildingType, number>();
      moonTargets.set(BuildingType.CRYSTAL_MINE, 2);
      targets.set('moon-1', moonTargets);

      // Plan actions
      const plans = planner.planBuildingActions(mockPlanets, currentBuildings, resources, targets);

      expect(plans.get('planet-1')).toBeDefined();
      expect(plans.get('moon-1')).toBeDefined();

      // Enqueue all actions
      for (const [celestialId, actions] of plans) {
        for (const action of actions) {
          const result = planner.enqueueAction(celestialId, action);
          expect(result).toBe(true);
        }
      }

      // Verify queues
      const planetQueue = planner.getQueue('planet-1');
      const moonQueue = planner.getQueue('moon-1');
      expect(planetQueue!.actions.length).toBe(5); // 3 metal mines + 2 solar plants
      expect(moonQueue!.actions.length).toBe(2); // 2 crystal mines

      // Execute planet queue
      const planetResources = resources.get('planet-1')!;
      let planetNext = planner.getNextAction('planet-1');
      expect(planetNext).not.toBeNull();

      // Start first action
      planner.startAction('planet-1', planetNext!.id);
      let updatedAction = planner.getQueue('planet-1')!.actions[0];
      expect(updatedAction.state).toBe(ActionState.IN_PROGRESS);

      // Complete first action
      planner.completeAction('planet-1', planetNext!.id);
      updatedAction = planner.getQueue('planet-1')!.actions[0];
      expect(updatedAction.state).toBe(ActionState.COMPLETED);

      // Get next action
      const secondNext = planner.getNextAction('planet-1');
      expect(secondNext).not.toBeNull();
      expect(secondNext!.id).not.toBe(planetNext!.id);
    });
  });

  describe('Celestial-Specific Building Restrictions', () => {
    it('should handle planet-only buildings correctly', () => {
      const currentBuildings = new Map<string, any[]>();
      currentBuildings.set('planet-1', []);
      currentBuildings.set('moon-1', []);

      const resources = createMockResourceState();

      const targets = new Map<string, Map<BuildingType, number>>();
      const planetTargets = new Map<BuildingType, number>();
      planetTargets.set(BuildingType.SOLAR_PLANT, 1);
      targets.set('planet-1', planetTargets);

      const moonTargets = new Map<BuildingType, number>();
      moonTargets.set(BuildingType.SOLAR_PLANT, 1); // Should not be planned
      targets.set('moon-1', moonTargets);

      const plans = planner.planBuildingActions(mockPlanets, currentBuildings, resources, targets);

      expect(plans.get('planet-1')).toHaveLength(1);
      expect(plans.get('moon-1')).toHaveLength(0); // Solar plant on moon not allowed
    });
  });

  describe('Multiple Concurrent Queues', () => {
    it('should manage multiple celestial queues independently', () => {
      const action1 = {
        id: 'action-planet-1',
        buildingType: BuildingType.METAL_MINE,
        celestialId: 'planet-1',
        targetLevel: 1,
        requiredResources: { metal: 1000, crystal: 500, deuterium: 0, energy: 0 },
        estimatedDuration: 30,
        priority: 100,
        createdAt: Date.now()
      };

      const action2 = {
        id: 'action-moon-1',
        buildingType: BuildingType.CRYSTAL_MINE,
        celestialId: 'moon-1',
        targetLevel: 1,
        requiredResources: { metal: 1000, crystal: 500, deuterium: 0, energy: 0 },
        estimatedDuration: 30,
        priority: 90,
        createdAt: Date.now()
      };

      planner.enqueueAction('planet-1', action1);
      planner.enqueueAction('moon-1', action2);

      // Start both
      planner.startAction('planet-1', action1.id);
      planner.startAction('moon-1', action2.id);

      const planetQueue = planner.getQueue('planet-1');
      const moonQueue = planner.getQueue('moon-1');

      expect(planetQueue!.actions[0].state).toBe(ActionState.IN_PROGRESS);
      expect(moonQueue!.actions[0].state).toBe(ActionState.IN_PROGRESS);

      // Complete planet
      planner.completeAction('planet-1', action1.id);

      expect(planetQueue!.completedCount).toBe(1);
      expect(moonQueue!.completedCount).toBe(0); // Moon not affected
    });
  });

  describe('Resource Availability Checking', () => {
    it('should verify building affordability', () => {
      const resources = createMockResourceState().get('planet-1')!;

      const action1 = {
        id: 'action-affordable',
        buildingType: BuildingType.METAL_MINE,
        celestialId: 'planet-1',
        targetLevel: 1,
        requiredResources: { metal: 100000, crystal: 50000, deuterium: 0, energy: 0 },
        estimatedDuration: 30,
        priority: 100,
        createdAt: Date.now()
      };

      const action2 = {
        id: 'action-unaffordable',
        buildingType: BuildingType.GAUSS_CANNON,
        celestialId: 'planet-1',
        targetLevel: 1,
        requiredResources: { metal: 1000000, crystal: 800000, deuterium: 500000, energy: 0 },
        estimatedDuration: 180,
        priority: 50,
        createdAt: Date.now()
      };

      expect(planner.canAffordAction(action1, resources)).toBe(true);
      expect(planner.canAffordAction(action2, resources)).toBe(false);
    });

    it('should estimate resource availability time', () => {
      const resources = createMockResourceState().get('planet-1')!;

      const action = {
        id: 'action-future',
        buildingType: BuildingType.FUSION_REACTOR,
        celestialId: 'planet-1',
        targetLevel: 1,
        requiredResources: { metal: 2000000, crystal: 1000000, deuterium: 500000, energy: 0 },
        estimatedDuration: 120,
        priority: 50,
        createdAt: Date.now()
      };

      const timeToReady = planner.estimateResourceAvailability(action, resources);
      expect(timeToReady).toBeGreaterThan(0);
      expect(Number.isFinite(timeToReady)).toBe(true);
    });
  });

  describe('Queue Cleanup', () => {
    it('should remove completed and cancelled actions', () => {
      const action1 = {
        id: 'action-1',
        buildingType: BuildingType.METAL_MINE,
        celestialId: 'planet-1',
        targetLevel: 1,
        requiredResources: { metal: 1000, crystal: 500, deuterium: 0, energy: 0 },
        estimatedDuration: 30,
        priority: 100,
        createdAt: Date.now()
      };

      const action2 = {
        id: 'action-2',
        buildingType: BuildingType.CRYSTAL_MINE,
        celestialId: 'planet-1',
        targetLevel: 1,
        requiredResources: { metal: 1000, crystal: 500, deuterium: 0, energy: 0 },
        estimatedDuration: 30,
        priority: 90,
        createdAt: Date.now()
      };

      const action3 = {
        id: 'action-3',
        buildingType: BuildingType.METAL_STORAGE,
        celestialId: 'planet-1',
        targetLevel: 1,
        requiredResources: { metal: 1000, crystal: 0, deuterium: 0, energy: 0 },
        estimatedDuration: 90,
        priority: 50,
        createdAt: Date.now()
      };

      planner.enqueueAction('planet-1', action1);
      planner.enqueueAction('planet-1', action2);
      planner.enqueueAction('planet-1', action3);

      // Complete action 1
      planner.startAction('planet-1', action1.id);
      planner.completeAction('planet-1', action1.id);

      // Cancel action 2
      planner.cancelAction('planet-1', action2.id);

      const queue = planner.getQueue('planet-1')!;
      expect(queue.actions.length).toBe(3);
      expect(queue.completedCount).toBe(1);

      // Clear completed and cancelled
      const cleared = planner.clearCompletedActions('planet-1');
      expect(cleared).toBe(2); // Both completed and cancelled are removed
      expect(queue.actions.length).toBe(1); // Only queued remains

      const remaining = queue.actions.map(a => a.id);
      expect(remaining).toContain('action-3');
    });
  });

  describe('Queue Statistics', () => {
    it('should provide accurate queue statistics', () => {
      const action1 = {
        id: 'action-1',
        buildingType: BuildingType.METAL_MINE,
        celestialId: 'planet-1',
        targetLevel: 1,
        requiredResources: { metal: 1000, crystal: 500, deuterium: 0, energy: 0 },
        estimatedDuration: 30,
        priority: 100,
        createdAt: Date.now()
      };

      const action2 = {
        id: 'action-2',
        buildingType: BuildingType.CRYSTAL_MINE,
        celestialId: 'planet-1',
        targetLevel: 1,
        requiredResources: { metal: 1000, crystal: 500, deuterium: 0, energy: 0 },
        estimatedDuration: 30,
        priority: 90,
        createdAt: Date.now()
      };

      planner.enqueueAction('planet-1', action1);
      planner.enqueueAction('planet-1', action2);

      planner.startAction('planet-1', action1.id);
      planner.failAction('planet-1', action1.id, 'Build cancelled');

      let stats = planner.getQueueStats();
      expect(stats.totalQueues).toBe(1);
      expect(stats.totalActions).toBe(2);
      expect(stats.queued).toBe(1);
      expect(stats.inProgress).toBe(0);
      expect(stats.totalFailed).toBe(1);

      planner.startAction('planet-1', action2.id);
      planner.completeAction('planet-1', action2.id);

      stats = planner.getQueueStats();
      expect(stats.totalCompleted).toBe(1);
      expect(stats.totalFailed).toBe(1);
    });
  });
});
