/**
 * Logger utility for consistent logging across the system
 */
export class Logger {
  private module: string;
  private levels = {
    DEBUG: 0,
    INFO: 1,
    WARN: 2,
    ERROR: 3,
  };
  private currentLevel: number = this.levels.INFO;

  constructor(module: string) {
    this.module = module;
  }

  public setLevel(level: keyof typeof this.levels): void {
    this.currentLevel = this.levels[level];
  }

  public debug(message: string, data?: unknown): void {
    if (this.currentLevel <= this.levels.DEBUG) {
      console.debug(
        `[${this.module}] DEBUG: ${message}`,
        data ? JSON.stringify(data) : ''
      );
    }
  }

  public info(message: string, data?: unknown): void {
    if (this.currentLevel <= this.levels.INFO) {
      console.info(
        `[${this.module}] INFO: ${message}`,
        data ? JSON.stringify(data) : ''
      );
    }
  }

  public warn(message: string, data?: unknown): void {
    if (this.currentLevel <= this.levels.WARN) {
      console.warn(
        `[${this.module}] WARN: ${message}`,
        data ? JSON.stringify(data) : ''
      );
    }
  }

  public error(message: string, error?: unknown): void {
    if (this.currentLevel <= this.levels.ERROR) {
      console.error(
        `[${this.module}] ERROR: ${message}`,
        error ? JSON.stringify(error) : ''
      );
    }
  }
}
