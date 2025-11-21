#!/usr/bin/env python3
"""
Example usage of the AstroEmpires Resource Scraper.

This script demonstrates how to use the scraper to monitor resources and buildings.
"""

import time
import logging
from datetime import datetime

from astroempires_scraper import ResourceScraper, MonitoringService


def setup_logging():
    """Set up logging for the example."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


def basic_scraping_example():
    """Example of basic scraping functionality."""
    print("=== Basic Scraping Example ===")
    
    # Note: This example uses mocked data since we can't hit the real site
    # In real usage, you would provide actual credentials and URLs
    
    with ResourceScraper(
        base_url="https://astroempires.com",
        timeout=30
    ) as scraper:
        
        try:
            # Get current resources
            print("Fetching resources...")
            # resources = scraper.get_resources("https://astroempires.com/account.aspx")
            # print(f"Energy: {resources.energy}")
            # print(f"Metal: {resources.metal}")
            # print(f"Crystal: {resources.crystal}")
            # print(f"Credits: {resources.credits}")
            # print(f"Timestamp: {resources.timestamp}")
            
            # Get current buildings
            print("Fetching buildings...")
            # buildings = scraper.get_buildings("https://astroempires.com/base.aspx")
            # for name, building in buildings.buildings.items():
            #     status = "upgrading" if building.is_upgrading else "complete"
            #     print(f"{name}: Level {building.level} ({status})")
            
            # Get complete game state
            print("Fetching complete game state...")
            # game_state = scraper.get_game_state()
            # print(f"Game state captured at: {game_state.timestamp}")
            
            print("Note: Actual scraping is disabled in this example.")
            print("Uncomment the code above and provide proper credentials to use live data.")
            
        except Exception as e:
            print(f"Error during scraping: {e}")


def monitoring_example():
    """Example of monitoring service usage."""
    print("\n=== Monitoring Service Example ===")
    
    # Create a mock scraper for demonstration
    import random
    from unittest.mock import Mock
    from astroempires_scraper.models import GameState, ResourceData, BuildingState, BuildingInfo
    
    def mock_get_game_state():
        """Mock function that simulates changing game state."""
        return GameState(
            resources=ResourceData(
                energy=1000 + random.randint(-50, 100),
                metal=2000 + random.randint(-100, 200),
                crystal=500 + random.randint(-25, 50),
                credits=10000 + random.randint(-500, 1000)
            ),
            buildings=BuildingState(buildings={
                "Solar Plant": BuildingInfo(name="Solar Plant", level=5),
                "Metal Mine": BuildingInfo(name="Metal Mine", level=3, is_upgrading=random.choice([True, False])),
                "Crystal Mine": BuildingInfo(name="Crystal Mine", level=2)
            })
        )
    
    mock_scraper = Mock()
    mock_scraper.get_game_state = mock_get_game_state
    
    # Create monitoring service
    with MonitoringService(mock_scraper, default_interval=2) as monitor:
        
        # Set up callbacks for different events
        def on_resource_update(resources):
            print(f"📊 Resources updated: Energy={resources.energy:.1f}, Metal={resources.metal:.1f}, Crystal={resources.crystal:.1f}, Credits={resources.credits:.1f}")
        
        def on_building_update(buildings):
            upgrading = buildings.get_upgrading_buildings()
            if upgrading:
                print(f"🏗️  {len(upgrading)} buildings upgrading: {[b.name for b in upgrading]}")
            else:
                print("🏗️  No buildings currently upgrading")
        
        def on_state_update(state):
            print(f"🔄 Game state updated at {state.timestamp.strftime('%H:%M:%S')}")
        
        def on_error(error_info):
            print(f"❌ Error: {error_info['error']}")
        
        # Subscribe to events
        monitor.subscribe(on_resource_update, 'resource_updates')
        monitor.subscribe(on_building_update, 'building_updates')
        monitor.subscribe(on_state_update, 'state_updates')
        monitor.subscribe(on_error, 'errors')
        
        # Start monitoring
        print("Starting monitoring for 10 seconds...")
        monitor.start_monitoring(interval=2)
        
        # Let it run for a bit
        time.sleep(10)
        
        # Stop monitoring (handled by context manager)
        print("Stopping monitoring...")
        
        # Show some analytics
        print("\n=== Resource Trends ===")
        for resource in ['energy', 'metal', 'crystal', 'credits']:
            trend = monitor.get_resource_trend(resource, hours=1)
            if trend['trend'] != 'insufficient_data':
                print(f"{resource.capitalize()}: {trend['trend']} ({trend['change']:+.1f}, {trend['rate']:+.1f}/hr)")


def advanced_usage_example():
    """Example of advanced usage with custom configuration."""
    print("\n=== Advanced Usage Example ===")
    
    from astroempires_scraper.utils import RetryConfig, RetryManager
    
    # Custom retry configuration
    custom_retry_config = RetryConfig(
        max_attempts=5,
        min_delay=0.5,
        max_delay=10.0,
        jitter=True
    )
    
    print(f"Custom retry config: {custom_retry_config.max_attempts} attempts, "
          f"{custom_retry_config.min_delay}s-{custom_retry_config.max_delay}s delay")
    
    # Example of using retry manager directly
    retry_manager = RetryManager(custom_retry_config)
    
    def flaky_function():
        """Function that might fail."""
        import random
        if random.random() < 0.7:  # 70% chance of failure
            raise ConnectionError("Random failure")
        return "Success!"
    
    try:
        result = retry_manager.execute_with_retry(flaky_function)
        print(f"Flaky function result: {result}")
    except Exception as e:
        print(f"Flaky function failed after retries: {e}")


def main():
    """Main example function."""
    setup_logging()
    
    print("AstroEmpires Resource Scraper Examples")
    print("=" * 50)
    
    # Run examples
    basic_scraping_example()
    monitoring_example()
    advanced_usage_example()
    
    print("\n" + "=" * 50)
    print("Examples completed!")
    print("\nTo use with real AstroEmpires data:")
    print("1. Set up proper authentication (cookies, headers, etc.)")
    print("2. Update base URLs to point to your server")
    print("3. Uncomment the actual scraping code in basic_scraping_example()")
    print("4. Adjust retry configurations based on your network conditions")


if __name__ == "__main__":
    main()
