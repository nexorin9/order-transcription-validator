/**
 * Configuration Management for Order Transcription Validator CLI
 */

interface Config {
  pythonBin: string;
  threshold: number;
  dataDir: string;
  outputDir: string;
  logLevel: string;
}

let config: Config = {
  pythonBin: 'python',
  threshold: 0.1,
  dataDir: './data',
  outputDir: './output',
  logLevel: 'info'
};

export function loadConfig(): Config {
  // 尝试从 .env 读取配置
  try {
    const homeDir = process.env.HOME || process.env.USERPROFILE || '.';
    const envPath = `${homeDir}/.order-validator.env`;

    // 读取环境变量或 .env 文件
    if (process.env.ORDER_VALIDATOR_PYTHON_BIN) {
      config.pythonBin = process.env.ORDER_VALIDATOR_PYTHON_BIN;
    }
    if (process.env.ORDER_VALIDATOR_THRESHOLD) {
      config.threshold = parseFloat(process.env.ORDER_VALIDATOR_THRESHOLD);
    }
    if (process.env.ORDER_VALIDATOR_DATA_DIR) {
      config.dataDir = process.env.ORDER_VALIDATOR_DATA_DIR;
    }
    if (process.env.ORDER_VALIDATOR_OUTPUT_DIR) {
      config.outputDir = process.env.ORDER_VALIDATOR_OUTPUT_DIR;
    }
    if (process.env.ORDER_VALIDATOR_LOG_LEVEL) {
      config.logLevel = process.env.ORDER_VALIDATOR_LOG_LEVEL;
    }
  } catch (e) {
    // 忽略配置读取错误，使用默认值
  }

  return config;
}

export function getConfig(): Config {
  return config;
}

export function setConfig(newConfig: Partial<Config>): void {
  config = { ...config, ...newConfig };
}