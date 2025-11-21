# AstroEmpires Automation Framework

A Python-based automation framework for AstroEmpires using Playwright browser automation. This framework handles browser session management, login flows, cookie persistence, and graceful page navigation.

## Features

- **Browser Automation**: Built on Playwright for reliable cross-browser automation
- **Session Management**: Handles login flows and maintains authenticated sessions
- **Cookie Persistence**: Automatically saves and loads cookies for session persistence
- **Configuration Management**: Pydantic-based configuration with environment variable support
- **Logging**: Structured logging with file and console output
- **CLI Interface**: Simple command-line interface for running tasks
- **Error Handling**: Graceful error handling and recovery

## Requirements

- Python 3.9+
- Poetry (for dependency management)

## Installation

### 1. Install Poetry

If you don't have Poetry installed, follow the [official installation guide](https://python-poetry.org/docs/#installation).

### 2. Install Dependencies

```bash
poetry install
```

This will:
- Create a virtual environment
- Install all required dependencies
- Install development dependencies for testing and linting

### 3. Install Browser Drivers

Playwright needs browser drivers for automation. Install them with:

```bash
poetry run playwright install
```

This installs Chromium, Firefox, and WebKit browsers used by Playwright.

### 4. Configure Credentials

Copy the environment template and add your credentials:

```bash
cp .env.example .env
```

Edit `.env` and add your AstroEmpires credentials:

```env
USERNAME=your_username
PASSWORD=your_password
UNIVERSE=1
PLANET=1
HEADLESS=true
BROWSER_TYPE=chromium
```

## Configuration

The application uses environment variables for configuration. All settings can be configured via the `.env` file:

### Required Settings

- `USERNAME`: Your AstroEmpires username
- `PASSWORD`: Your AstroEmpires password

### Optional Settings

- `UNIVERSE`: Game universe number (default: 1)
- `PLANET`: Starting planet (default: not set)
- `HEADLESS`: Run browser in headless mode (default: true)
- `BROWSER_TYPE`: Browser to use - chromium, firefox, or webkit (default: chromium)
- `TIMEOUT`: Page timeout in milliseconds (default: 30000)
- `PROXY_URL`: Optional proxy URL for browser connection
- `LOG_LEVEL`: Logging level - DEBUG, INFO, WARNING, ERROR (default: INFO)

## Usage

### Initialize Configuration

Set up the project configuration:

```bash
poetry run astroempires-automation init
```

This creates a `.env` file from the template if it doesn't exist.

### Run Smoke Test

Verify the framework is working by running a login test:

```bash
poetry run astroempires-automation login
```

Options:
- `--headless`: Run in headless mode (default: true)
- `--log-level`: Set logging level (default: INFO)

Example with options:

```bash
poetry run astroempires-automation login --headless=false --log-level=DEBUG
```

## Project Structure

```
astroempires/
├── __init__.py           # Package initialization
├── config.py             # Configuration management (Pydantic/BaseSettings)
├── browser.py            # Browser session management
├── session.py            # Game session with login flow
├── cli.py                # Command-line interface
└── automation.log        # Log file (created on first run)

.env.example              # Configuration template
.env                      # Your configuration (create from template)
pyproject.toml            # Poetry project configuration
README.md                 # This file
```

## How It Works

### Browser Session

The `BrowserSession` class handles:
- Browser instance lifecycle (start/stop)
- Page creation and management
- Cookie persistence (automatic save/load)
- Navigation with error handling
- Configurable timeouts and proxy support

### Game Session

The `GameSession` class manages:
- Authentication state detection
- Login flow automation
- Cookie-based session persistence
- Universe/planet navigation

### Login Flow

1. Check if already authenticated (via cookie persistence)
2. If not authenticated, navigate to login page
3. Fill credentials into login form
4. Submit login
5. Wait for navigation to complete
6. Verify successful login
7. Save cookies for next session

## Logging

Logs are written to both console and file:

- **Console**: Real-time feedback during execution
- **File**: Detailed logs saved to `logs/automation.log`

Set `LOG_LEVEL` environment variable to control verbosity:
- `DEBUG`: Detailed diagnostic information
- `INFO`: General operational information
- `WARNING`: Warning messages for potential issues
- `ERROR`: Error messages for failures

## Development

### Install Development Dependencies

```bash
poetry install --with dev
```

### Run Tests

```bash
poetry run pytest
```

### Code Formatting

```bash
poetry run black astroempires/
poetry run isort astroempires/
```

### Linting

```bash
poetry run flake8 astroempires/
poetry run mypy astroempires/
```

## Troubleshooting

### Browser Installation Issues

If Playwright browser installation fails:

```bash
poetry run playwright install --with-deps
```

### Login Failures

1. Check credentials in `.env` file
2. Verify username/password are correct
3. Check logs: `cat logs/automation.log`
4. Try with `--headless=false` to see what's happening
5. Increase timeout if pages load slowly

### Network Issues

If you're behind a proxy:

```env
PROXY_URL=http://proxy-server:port
```

### Cookie/Session Issues

Delete cached cookies to force fresh login:

```bash
rm -rf data/cookies/cookies.json
```

## License

Proprietary - AstroEmpires Automation Project

## Support

For issues or questions, check the logs and ensure:
1. All dependencies are installed (`poetry install`)
2. Browsers are installed (`poetry run playwright install`)
3. Configuration is correct (`.env` file)
4. Internet connection is working
5. AstroEmpires website is accessible
