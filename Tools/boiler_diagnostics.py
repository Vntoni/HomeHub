"""Read-only boiler state and installed SDK contract; never send device commands."""
import asyncio
import logging
import os
from pathlib import Path
from importlib.metadata import version
from dotenv import load_dotenv
import ariston

async def main():
    logging.disable(logging.CRITICAL)
    print('Ariston SDK:', version('ariston'), flush=True)
    for proc in Path('/proc').glob('[0-9]*'):
        try:
            name = (proc / 'comm').read_text().strip()
            if 'BazaDomowa' in name:
                print('Running application:', proc.name, (proc / 'exe').resolve(), flush=True)
        except (OSError, PermissionError):
            pass
    for path in [Path.home()/'app/BazaDomowa/.env', Path.home()/'.config/bazadomowa/.env']:
        if path.exists():
            load_dotenv(path)
            break
    try:
        client = await asyncio.wait_for(ariston.async_hello(os.environ['AIRSTAGE_USER'],
            os.environ['ARISTON_PWD'], os.environ['ARISTON_DEVICE_ID'], True, 'en-US'), 45)
        print('Boiler class:', type(client).__name__, flush=True)
        await asyncio.wait_for(client.async_update_state(), 30)
        for name in ['water_heater_current_mode_text', 'water_heater_current_temperature',
                     'water_heater_target_temperature', 'water_heater_power_value']:
            try:
                print(name, getattr(client, name), flush=True)
            except Exception as exc:
                print(name, type(exc).__name__, flush=True)
        print('Supported modes:', list(client.water_heater_mode.__members__), flush=True)
        try:
            await asyncio.wait_for(client.async_update_energy(), 30)
            print('Energy history read: OK', flush=True)
        except Exception as exc:
            print('Energy history read:', type(exc).__name__, flush=True)
    except Exception as exc:
        # Never print exception text: SDK errors may include account/device identifiers.
        print('Read-only boiler probe failed:', type(exc).__name__, flush=True)
        raise SystemExit(1)

if __name__ == "__main__":
    asyncio.run(main())
