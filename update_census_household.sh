#!/bin/bash

# Census Household Update Script
# This script updates Census Household DocType with child tables and fixes options

BASE_PATH="${BASE_PATH:-$(cd "$(dirname "$0")" && pwd)/referral/referral_management/doctype}"

echo "=========================================="
echo "Census Household Update Script"
echo "=========================================="
echo ""
echo "This script will:"
echo "  1. Create 3 new child table DocTypes"
echo "  2. Update Census Household DocType"
echo "  3. Replace old multi-field structure with tables"
echo "  4. Fix all options to use 0/1/2 format"
echo ""
echo "Base path: $BASE_PATH"
echo ""

# Confirmation
read -p "Have you backed up your data? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]
then
    echo "Please backup first: bench --site referral-management.local backup"
    exit 1
fi

echo ""
echo "Step 1: Creating new child table directories..."

CHILD_TABLES=(
    "census_cooking_fuel"
    "census_water_source"
    "census_building_material"
)

for doctype in "${CHILD_TABLES[@]}"; do
    mkdir -p "$BASE_PATH/$doctype"
    touch "$BASE_PATH/$doctype/__init__.py"
    echo "  ✓ Created $doctype/"
done

echo ""
echo "Step 2: Creating Census Cooking Fuel child table..."

cat > "$BASE_PATH/census_cooking_fuel/census_cooking_fuel.json" << 'EOF'
{
 "actions": [],
 "creation": "2026-02-20 10:00:00.000000",
 "doctype": "DocType",
 "engine": "InnoDB",
 "field_order": [
  "fuel"
 ],
 "fields": [
  {
   "fieldname": "fuel",
   "fieldtype": "Link",
   "in_list_view": 1,
   "label": "Cooking Fuel",
   "options": "Cooking Fuel Master",
   "reqd": 1
  }
 ],
 "index_web_pages_for_search": 1,
 "istable": 1,
 "links": [],
 "modified": "2026-02-20 10:00:00.000000",
 "modified_by": "Administrator",
 "module": "Referral Management",
 "name": "Census Cooking Fuel",
 "owner": "Administrator",
 "permissions": [],
 "sort_field": "creation",
 "sort_order": "ASC",
 "states": []
}
EOF

cat > "$BASE_PATH/census_cooking_fuel/census_cooking_fuel.py" << 'EOF'
# Copyright (c) 2026, SEARCH and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class CensusCookingFuel(Document):
	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		fuel: DF.Link
		parent: DF.Data
		parentfield: DF.Data
		parenttype: DF.Data

	pass
EOF

echo "  ✓ Created Census Cooking Fuel"

echo ""
echo "Step 3: Creating Census Water Source child table..."

cat > "$BASE_PATH/census_water_source/census_water_source.json" << 'EOF'
{
 "actions": [],
 "creation": "2026-02-20 10:00:00.000000",
 "doctype": "DocType",
 "engine": "InnoDB",
 "field_order": [
  "source"
 ],
 "fields": [
  {
   "fieldname": "source",
   "fieldtype": "Link",
   "in_list_view": 1,
   "label": "Water Source",
   "options": "Water Source Master",
   "reqd": 1
  }
 ],
 "index_web_pages_for_search": 1,
 "istable": 1,
 "links": [],
 "modified": "2026-02-20 10:00:00.000000",
 "modified_by": "Administrator",
 "module": "Referral Management",
 "name": "Census Water Source",
 "owner": "Administrator",
 "permissions": [],
 "sort_field": "creation",
 "sort_order": "ASC",
 "states": []
}
EOF

cat > "$BASE_PATH/census_water_source/census_water_source.py" << 'EOF'
# Copyright (c) 2026, SEARCH and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class CensusWaterSource(Document):
	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		parent: DF.Data
		parentfield: DF.Data
		parenttype: DF.Data
		source: DF.Link

	pass
EOF

echo "  ✓ Created Census Water Source"

echo ""
echo "Step 4: Creating Census Building Material child table..."

cat > "$BASE_PATH/census_building_material/census_building_material.json" << 'EOF'
{
 "actions": [],
 "creation": "2026-02-20 10:00:00.000000",
 "doctype": "DocType",
 "engine": "InnoDB",
 "field_order": [
  "material_type",
  "material"
 ],
 "fields": [
  {
   "fieldname": "material_type",
   "fieldtype": "Select",
   "in_list_view": 1,
   "label": "Material Type",
   "options": "Wall\nRoof\nFloor",
   "reqd": 1
  },
  {
   "fieldname": "material",
   "fieldtype": "Link",
   "in_list_view": 1,
   "label": "Material",
   "options": "Material Master",
   "reqd": 1
  }
 ],
 "index_web_pages_for_search": 1,
 "istable": 1,
 "links": [],
 "modified": "2026-02-20 10:00:00.000000",
 "modified_by": "Administrator",
 "module": "Referral Management",
 "name": "Census Building Material",
 "owner": "Administrator",
 "permissions": [],
 "sort_field": "creation",
 "sort_order": "ASC",
 "states": []
}
EOF

cat > "$BASE_PATH/census_building_material/census_building_material.py" << 'EOF'
# Copyright (c) 2026, SEARCH and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class CensusBuildingMaterial(Document):
	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		material: DF.Link
		material_type: DF.Literal["Wall", "Roof", "Floor"]
		parent: DF.Data
		parentfield: DF.Data
		parenttype: DF.Data

	pass
EOF

echo "  ✓ Created Census Building Material"

echo ""
echo "Step 5: Backing up old Census Household files..."

CENSUS_HH_PATH="$BASE_PATH/census_household"
if [ -f "$CENSUS_HH_PATH/census_household.json" ]; then
    cp "$CENSUS_HH_PATH/census_household.json" "$CENSUS_HH_PATH/census_household.json.backup"
    cp "$CENSUS_HH_PATH/census_household.py" "$CENSUS_HH_PATH/census_household.py.backup"
    echo "  ✓ Backed up to .backup files"
else
    echo "  ⚠ No existing Census Household found (this is OK for fresh install)"
fi

echo ""
echo "Step 6: Updating Census Household DocType..."

cat > "$CENSUS_HH_PATH/census_household.json" << 'EOFMAIN'
{
 "actions": [],
 "allow_rename": 1,
 "autoname": "format:HH-{village_number}-{house_number}-{family_number}",
 "creation": "2026-02-18 10:00:00.000000",
 "doctype": "DocType",
 "engine": "InnoDB",
 "field_order": [
  "identification_section",
  "village_number",
  "register_page_number",
  "house_number",
  "family_number",
  "old_household_number",
  "old_family_number",
  "column_break_basic",
  "total_family_members",
  "mobile_number",
  "village",
  "family_head_section",
  "caste_of_head",
  "religion_of_head",
  "dev",
  "property_section",
  "wet_land_acre",
  "wet_land_guntha",
  "dry_land_acre",
  "dry_land_guntha",
  "well_in_farm",
  "housing_section",
  "building_materials",
  "electricity_connection",
  "house_ownership",
  "total_rooms",
  "column_break_housing",
  "separate_bathroom",
  "toilet_present",
  "toilet_usage",
  "facilities_section",
  "cooking_fuels",
  "external_kitchen",
  "water_sources",
  "column_break_facilities",
  "bednet_available",
  "bednet_usage",
  "total_bednets",
  "total_beds",
  "schemes_section",
  "ration_card",
  "health_scheme_card",
  "family_members_section",
  "family_members",
  "occupations_section",
  "occupations",
  "household_items_section",
  "household_items",
  "livestock_section",
  "livestock",
  "cowshed_present",
  "cowshed_location"
 ],
 "fields": [
  {
   "fieldname": "identification_section",
   "fieldtype": "Section Break",
   "label": "Household Identification"
  },
  {
   "fieldname": "village_number",
   "fieldtype": "Int",
   "in_list_view": 1,
   "label": "Village Number",
   "reqd": 1
  },
  {
   "fieldname": "register_page_number",
   "fieldtype": "Int",
   "label": "Register Page Number"
  },
  {
   "fieldname": "house_number",
   "fieldtype": "Int",
   "in_list_view": 1,
   "label": "House Number",
   "reqd": 1
  },
  {
   "fieldname": "family_number",
   "fieldtype": "Int",
   "in_list_view": 1,
   "label": "Family Number",
   "reqd": 1
  },
  {
   "fieldname": "old_household_number",
   "fieldtype": "Data",
   "label": "Old Household Number"
  },
  {
   "fieldname": "old_family_number",
   "fieldtype": "Data",
   "label": "Old Family Number"
  },
  {
   "fieldname": "column_break_basic",
   "fieldtype": "Column Break"
  },
  {
   "fieldname": "total_family_members",
   "fieldtype": "Int",
   "label": "Total Family Members",
   "reqd": 1
  },
  {
   "fieldname": "mobile_number",
   "fieldtype": "Data",
   "label": "Mobile Number"
  },
  {
   "fieldname": "village",
   "fieldtype": "Link",
   "label": "Village",
   "options": "Village"
  },
  {
   "fieldname": "family_head_section",
   "fieldtype": "Section Break",
   "label": "Family Head Information"
  },
  {
   "fieldname": "caste_of_head",
   "fieldtype": "Link",
   "label": "Caste of Head",
   "options": "Caste Master"
  },
  {
   "fieldname": "religion_of_head",
   "fieldtype": "Link",
   "label": "Religion of Head",
   "options": "Religion Master"
  },
  {
   "fieldname": "dev",
   "fieldtype": "Int",
   "label": "Dev Number"
  },
  {
   "fieldname": "property_section",
   "fieldtype": "Section Break",
   "label": "Land & Property"
  },
  {
   "fieldname": "wet_land_acre",
   "fieldtype": "Float",
   "label": "Wet Land (Acres)",
   "precision": "2"
  },
  {
   "fieldname": "wet_land_guntha",
   "fieldtype": "Float",
   "label": "Wet Land (Guntha)",
   "precision": "2"
  },
  {
   "fieldname": "dry_land_acre",
   "fieldtype": "Float",
   "label": "Dry Land (Acres)",
   "precision": "2"
  },
  {
   "fieldname": "dry_land_guntha",
   "fieldtype": "Float",
   "label": "Dry Land (Guntha)",
   "precision": "2"
  },
  {
   "fieldname": "well_in_farm",
   "fieldtype": "Select",
   "label": "Well in Farm",
   "options": "0\n1\n2"
  },
  {
   "fieldname": "housing_section",
   "fieldtype": "Section Break",
   "label": "Housing Details"
  },
  {
   "fieldname": "building_materials",
   "fieldtype": "Table",
   "label": "Building Materials",
   "options": "Census Building Material",
   "description": "Add wall, roof, and floor materials"
  },
  {
   "default": "2",
   "fieldname": "electricity_connection",
   "fieldtype": "Select",
   "label": "Electricity Connection",
   "options": "0\n1\n2"
  },
  {
   "default": "2",
   "fieldname": "house_ownership",
   "fieldtype": "Select",
   "label": "House Ownership",
   "options": "0\n1\n2"
  },
  {
   "fieldname": "total_rooms",
   "fieldtype": "Int",
   "label": "Total Rooms"
  },
  {
   "fieldname": "column_break_housing",
   "fieldtype": "Column Break"
  },
  {
   "default": "2",
   "fieldname": "separate_bathroom",
   "fieldtype": "Select",
   "label": "Separate Bathroom",
   "options": "0\n1\n2"
  },
  {
   "default": "2",
   "fieldname": "toilet_present",
   "fieldtype": "Select",
   "label": "Toilet Present",
   "options": "0\n1\n2"
  },
  {
   "depends_on": "eval:doc.toilet_present=='1'",
   "fieldname": "toilet_usage",
   "fieldtype": "Select",
   "label": "Toilet Usage",
   "options": "0\n1\n2"
  },
  {
   "fieldname": "facilities_section",
   "fieldtype": "Section Break",
   "label": "Facilities"
  },
  {
   "fieldname": "cooking_fuels",
   "fieldtype": "Table",
   "label": "Cooking Fuels",
   "options": "Census Cooking Fuel",
   "description": "Add multiple cooking fuel types"
  },
  {
   "default": "2",
   "fieldname": "external_kitchen",
   "fieldtype": "Select",
   "label": "External Kitchen",
   "options": "0\n1\n2"
  },
  {
   "fieldname": "water_sources",
   "fieldtype": "Table",
   "label": "Water Sources",
   "options": "Census Water Source",
   "description": "Add multiple water sources"
  },
  {
   "fieldname": "column_break_facilities",
   "fieldtype": "Column Break"
  },
  {
   "default": "2",
   "fieldname": "bednet_available",
   "fieldtype": "Select",
   "label": "Bednet Available",
   "options": "0\n1\n2"
  },
  {
   "depends_on": "eval:doc.bednet_available=='1'",
   "fieldname": "bednet_usage",
   "fieldtype": "Select",
   "label": "Bednet Usage",
   "options": "0\n1\n2"
  },
  {
   "depends_on": "eval:doc.bednet_available=='1'",
   "fieldname": "total_bednets",
   "fieldtype": "Int",
   "label": "Total Bednets"
  },
  {
   "fieldname": "total_beds",
   "fieldtype": "Int",
   "label": "Total Beds"
  },
  {
   "fieldname": "schemes_section",
   "fieldtype": "Section Break",
   "label": "Government Schemes"
  },
  {
   "fieldname": "ration_card",
   "fieldtype": "Link",
   "label": "Ration Card",
   "options": "Ration Card Master"
  },
  {
   "fieldname": "health_scheme_card",
   "fieldtype": "Link",
   "label": "Health Scheme Card",
   "options": "Health Scheme Master"
  },
  {
   "collapsible": 1,
   "fieldname": "family_members_section",
   "fieldtype": "Section Break",
   "label": "Family Members"
  },
  {
   "fieldname": "family_members",
   "fieldtype": "Table",
   "label": "Family Members",
   "options": "Census Family Member"
  },
  {
   "collapsible": 1,
   "fieldname": "occupations_section",
   "fieldtype": "Section Break",
   "label": "Occupations"
  },
  {
   "fieldname": "occupations",
   "fieldtype": "Table",
   "label": "Occupations",
   "options": "Census Occupation"
  },
  {
   "collapsible": 1,
   "fieldname": "household_items_section",
   "fieldtype": "Section Break",
   "label": "Household Items & Amenities"
  },
  {
   "fieldname": "household_items",
   "fieldtype": "Table",
   "label": "Household Items",
   "options": "Census Household Item"
  },
  {
   "collapsible": 1,
   "fieldname": "livestock_section",
   "fieldtype": "Section Break",
   "label": "Livestock"
  },
  {
   "fieldname": "livestock",
   "fieldtype": "Table",
   "label": "Livestock",
   "options": "Census Livestock"
  },
  {
   "default": "2",
   "fieldname": "cowshed_present",
   "fieldtype": "Select",
   "label": "Cowshed Present",
   "options": "0\n1\n2"
  },
  {
   "depends_on": "eval:doc.cowshed_present=='1'",
   "fieldname": "cowshed_location",
   "fieldtype": "Select",
   "label": "Cowshed Location",
   "options": "0\n1\n2"
  }
 ],
 "index_web_pages_for_search": 1,
 "links": [],
 "modified": "2026-02-23 16:00:00.000000",
 "modified_by": "Administrator",
 "module": "Referral Management",
 "name": "Census Household",
 "naming_rule": "Expression",
 "owner": "Administrator",
 "permissions": [
  {
   "create": 1,
   "delete": 1,
   "email": 1,
   "export": 1,
   "print": 1,
   "read": 1,
   "report": 1,
   "role": "System Manager",
   "share": 1,
   "write": 1
  }
 ],
 "sort_field": "creation",
 "sort_order": "DESC",
 "states": [],
 "track_changes": 1
}
EOFMAIN

cat > "$CENSUS_HH_PATH/census_household.py" << 'EOFPY'
# Copyright (c) 2026, SEARCH and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class CensusHousehold(Document):
	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from census_building_material import CensusBuildingMaterial
		from census_cooking_fuel import CensusCookingFuel
		from census_family_member import CensusFamilyMember
		from census_household_item import CensusHouseholdItem
		from census_livestock import CensusLivestock
		from census_occupation import CensusOccupation
		from census_water_source import CensusWaterSource
		from frappe.types import DF

		bednet_available: DF.Literal["0", "1", "2"]
		bednet_usage: DF.Literal["0", "1", "2"]
		building_materials: DF.Table[CensusBuildingMaterial]
		caste_of_head: DF.Link | None
		cooking_fuels: DF.Table[CensusCookingFuel]
		cowshed_location: DF.Literal["0", "1", "2"]
		cowshed_present: DF.Literal["0", "1", "2"]
		dev: DF.Int
		dry_land_acre: DF.Float
		dry_land_guntha: DF.Float
		electricity_connection: DF.Literal["0", "1", "2"]
		external_kitchen: DF.Literal["0", "1", "2"]
		family_members: DF.Table[CensusFamilyMember]
		family_number: DF.Int
		health_scheme_card: DF.Link | None
		house_number: DF.Int
		house_ownership: DF.Literal["0", "1", "2"]
		household_items: DF.Table[CensusHouseholdItem]
		livestock: DF.Table[CensusLivestock]
		mobile_number: DF.Data | None
		occupations: DF.Table[CensusOccupation]
		old_family_number: DF.Data | None
		old_household_number: DF.Data | None
		ration_card: DF.Link | None
		register_page_number: DF.Int
		religion_of_head: DF.Link | None
		separate_bathroom: DF.Literal["0", "1", "2"]
		toilet_present: DF.Literal["0", "1", "2"]
		toilet_usage: DF.Literal["0", "1", "2"]
		total_beds: DF.Int
		total_bednets: DF.Int
		total_family_members: DF.Int
		total_rooms: DF.Int
		village: DF.Link | None
		village_number: DF.Int
		water_sources: DF.Table[CensusWaterSource]
		well_in_farm: DF.Literal["0", "1", "2"]
		wet_land_acre: DF.Float
		wet_land_guntha: DF.Float

	def validate(self):
		"""Validate family member count matches child table"""
		if self.family_members:
			actual_count = len(self.family_members)
			if self.total_family_members != actual_count:
				frappe.msgprint(
					f"Warning: Total family members ({self.total_family_members}) "
					f"doesn't match actual count ({actual_count})"
				)
EOFPY

echo "  ✓ Updated Census Household DocType"

echo ""
echo "=========================================="
echo "✅ SUCCESS!"
echo "=========================================="
echo ""
echo "All files have been created/updated at:"
echo "$BASE_PATH"
echo ""
echo "IMPORTANT NEXT STEPS:"
echo ""
echo "1. Clear cache and migrate:"
echo "   cd <your-bench>"
echo "   bench --site referral-management.local clear-cache"
echo "   bench --site referral-management.local migrate"
echo ""
echo "2. Update Material Master data:"
echo "   - Import material_master_updated_import.csv"
echo "   - This adds unique names for materials"
echo ""
echo "3. If you have existing data, run migration:"
echo "   - See UPDATE_GUIDE.md for migration script"
echo "   - Migrates old fuel_1/2/3 to new tables"
echo ""
echo "Changes made:"
echo "  ✓ Created Census Cooking Fuel (child table)"
echo "  ✓ Created Census Water Source (child table)"
echo "  ✓ Created Census Building Material (child table)"
echo "  ✓ Updated Census Household (removed 15 fields, added 3 tables)"
echo "  ✓ Fixed all options to use 0/1/2 format"
echo ""
echo "Backup files saved as .backup in census_household folder"
echo ""
