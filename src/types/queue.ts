import { BuildingAction } from './buildings';

/**
 * Represents the state of a queued action
 */
export enum ActionState {
  QUEUED = 'queued',
  IN_PROGRESS = 'in_progress',
  COMPLETED = 'completed',
  FAILED = 'failed',
  CANCELLED = 'cancelled'
}

/**
 * Represents a queued action with its execution state
 */
export interface QueuedAction extends BuildingAction {
  state: ActionState;
  startedAt?: number;
  completedAt?: number;
  error?: string;
}

/**
 * Configuration for build queue management
 */
export interface QueueConfig {
  maxQueueLength: number;
  maxConcurrentBuilds: number;
  allowQueueOverflow: boolean;
}

/**
 * Represents the build queue
 */
export interface BuildQueue {
  celestialId: string;
  actions: QueuedAction[];
  completedCount: number;
  failedCount: number;
  lastUpdated: number;
}
