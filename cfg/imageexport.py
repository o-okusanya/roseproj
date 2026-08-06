import os
import logging
logger = logging.getLogger(__name__)

def save_html(fig, path):
    """Save plotly figure as HTML."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fig.write_html(path)
    logger.debug(f"Saved HTML: {path}")

def html_to_svg(html_path, svg_path):
    """Convert saved HTML to SVG using playwright."""
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page    = browser.new_page(viewport={"width": 1400, "height": 900})
            page.goto(f"file://{os.path.abspath(html_path)}")
            # Wait for plotly to finish rendering
            page.wait_for_selector(".main-svg", timeout=15000)
            page.wait_for_timeout(1000)
            # Get the SVG element and save it
            svg_content = page.locator(".main-svg").first.inner_html()
            svg_content = f'<svg xmlns="http://www.w3.org/2000/svg">{svg_content}</svg>'
            with open(svg_path, "w", encoding="utf-8") as f:
                f.write(svg_content)
            browser.close()
            logger.debug(f"Saved SVG: {svg_path}")
    except Exception as e:
        logger.error(f"Failed to export SVG ({svg_path}): {e}")

def html_to_png(html_path, png_path, scale=2):
    """Convert saved HTML to PNG using playwright."""
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page    = browser.new_page(viewport={"width": 1400, "height": 900})
            page.goto(f"file://{os.path.abspath(html_path)}")
            page.wait_for_selector(".main-svg", timeout=15000)
            page.wait_for_timeout(1000)
            page.locator(".main-svg").first.screenshot(
                path        = png_path,
                scale       = "device"
            )
            browser.close()
            logger.debug(f"Saved PNG: {png_path}")
    except Exception as e:
        logger.error(f"Failed to export PNG ({png_path}): {e}")

def save_all(fig, base_path):
    """
    Save HTML, SVG and PNG from a plotly figure.
    base_path should be without extension e.g. /output/daily_rose
    """
    html_path = f"{base_path}.html"
    svg_path  = f"{base_path}.svg"
    png_path  = f"{base_path}.png"

    save_html(fig, html_path)
    html_to_svg(html_path, svg_path)
    html_to_png(html_path, png_path)