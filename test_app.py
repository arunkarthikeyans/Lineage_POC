"""Test script to check app functionality"""
import asyncio
import aiofiles
from pathlib import Path

async def test_template_read():
    """Test if template can be read"""
    html_file = Path("templates/index.html")
    if html_file.exists():
        async with aiofiles.open(html_file, 'r', encoding='utf-8') as f:
            content = await f.read()
            print(f"OK - Template read successfully - Length: {len(content)} chars")
            return True
    else:
        print(f"ERROR - Template not found at: {html_file}")
        return False

async def test_manifest_load():
    """Test if manifest can be loaded"""
    from app import load_manifest, MANIFEST_PATH
    if MANIFEST_PATH.exists():
        manifest = await load_manifest()
        if manifest:
            print(f"OK - Manifest loaded successfully")
            return True
        else:
            print("ERROR - Manifest file exists but couldn't be loaded")
        return False
    else:
        print(f"ERROR - Manifest not found at: {MANIFEST_PATH}")
        return False

if __name__ == "__main__":
    print("Testing application components...")
    print("-" * 60)
    
    asyncio.run(test_template_read())
    asyncio.run(test_manifest_load())
    
    print("-" * 60)
    print("Test complete!")
