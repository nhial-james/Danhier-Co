"""Shared locations for the build and test scripts.

The tools live in `_site_tools/` inside the website repository, so the website is the parent folder.
(An older layout with the website in a sibling folder called `belgrade_template.webflow.io` is also supported.)
The brand package (logos, favicons, Open Graph images) is not in the repository; it is looked for next to the
repository folder, or wherever the DANHIER_BRAND_DIR environment variable points.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_parent = os.path.dirname(HERE)
SITE = _parent if os.path.exists(os.path.join(_parent, 'index.html')) else os.path.join(_parent, 'belgrade_template.webflow.io')
SITE = os.path.normpath(SITE)
PROJECT = os.path.dirname(SITE)
BRAND = os.path.normpath(os.environ.get('DANHIER_BRAND_DIR') or os.path.join(PROJECT, 'brand'))
