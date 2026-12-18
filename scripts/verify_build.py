import sys
import xml.etree.ElementTree as ET
root = ET.parse(sys.argv[1]).getroot()
assert root.tag == "roblox"
classes = {item.attrib.get("class") for item in root.iter("Item")}
assert {"Script", "LocalScript", "ModuleScript", "SpawnLocation", "Part"} <= classes, classes
print("Place XML and expected instance classes verified; no runtime validation")
