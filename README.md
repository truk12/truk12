# AstroEmpires Resource Scraper

A Python library for scraping live resource data and building states from AstroEmpires with retry logic, timestamping, and monitoring capabilities.

## Features

- **Resource Scraping**: Extract energy, metal, crystal, and credits data
- **Building State Monitoring**: Track current building levels and construction status
- **Retry Logic**: Automatic retry with exponential backoff for transient failures
- **Timestamp Tracking**: All data includes capture timestamps
- **Structured Data**: Use of dataclasses for clean data representation
- **Monitoring Service**: Query or subscribe to resource updates
- **Lightweight Testing**: Mock-based tests without hitting live sites

## Installation

```bash
pip install -e .
```

For development:
```bash
pip install -e ".[dev]"
```

## Quick Start

```python
from astroempires_scraper import ResourceScraper, MonitoringService

# Initialize scraper
scraper = ResourceScraper()

# Get current resources
resources = scraper.get_resources()
print(f"Energy: {resources.energy}, Metal: {resources.metal}")

# Initialize monitoring service
monitor = MonitoringService(scraper)

# Subscribe to updates
def on_update(data):
    print(f"Resource update: {data}")

monitor.subscribe(on_update)
monitor.start_monitoring(interval=60)  # Update every 60 seconds
```

## Development

Run tests:
```bash
pytest
```

Run linting:
```bash
black src tests
flake8 src tests
mypy src
```
