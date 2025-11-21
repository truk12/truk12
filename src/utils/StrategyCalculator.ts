import { UpgradeStrategy } from '../types';

/**
 * Calculates priority boost based on building category and upgrade strategy
 */
export function calculateUpgradeStrategy(
  category: 'economy' | 'military' | 'defense',
  strategy: UpgradeStrategy
): number {
  const boosts = {
    [UpgradeStrategy.BALANCED]: {
      economy: 0,
      military: 0,
      defense: 0,
    },
    [UpgradeStrategy.ECONOMY_FIRST]: {
      economy: 30,
      military: -10,
      defense: 0,
    },
    [UpgradeStrategy.MILITARY_FIRST]: {
      economy: -10,
      military: 30,
      defense: 5,
    },
    [UpgradeStrategy.DEFENSE_FIRST]: {
      economy: 0,
      military: 5,
      defense: 30,
    },
  };

  const categoryBoosts = boosts[strategy];
  return categoryBoosts[category] ?? 0;
}

/**
 * Determine recommended strategy based on game state analysis
 */
export function getRecommendedStrategy(
  militaryBuildings: number,
  economyBuildings: number,
  defenseBuildings: number,
  enemyThreats: number
): UpgradeStrategy {
  // If under threat, prioritize defense
  if (enemyThreats > 0) {
    return UpgradeStrategy.DEFENSE_FIRST;
  }

  // If military buildings are significantly behind, catch up
  if (militaryBuildings < economyBuildings * 0.5) {
    return UpgradeStrategy.MILITARY_FIRST;
  }

  // If defense is very low relative to military, focus on defense
  if (defenseBuildings < militaryBuildings * 0.4) {
    return UpgradeStrategy.DEFENSE_FIRST;
  }

  // Default to balanced
  return UpgradeStrategy.BALANCED;
}
