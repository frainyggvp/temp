import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

RESOURCES_DIR = os.path.join(BASE_DIR, "resources")
ICONS_DIR = os.path.join(RESOURCES_DIR, "icon")
PHOTOS_DIR = os.path.join(RESOURCES_DIR, "products")

APP_ICON_ICO = os.path.join(ICONS_DIR, "icon.ico")
APP_ICON_PNG = os.path.join(ICONS_DIR, "icon.png")
APP_LOGO = os.path.join(ICONS_DIR, "icon.png")

PICTURE_PNG = os.path.join(RESOURCES_DIR, "picture.png")