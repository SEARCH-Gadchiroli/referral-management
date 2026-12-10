#!/bin/bash

# Census Data Management System - Complete Setup Script
# This script creates all DocTypes needed for the census system

BASE_PATH="${BASE_PATH:-$(cd "$(dirname "$0")" && pwd)/referral/referral_management/doctype}"

echo "=========================================="
echo "Census System DocType Generator"
echo "=========================================="
echo ""
echo "Base path: $BASE_PATH"
echo ""

# Create all directories
echo "Step 1: Creating directories..."

DOCTYPES=(
    "caste_master"
    "religion_master"
    "marital_status_master"
    "education_master"
    "occupation_master"
    "material_master"
    "cooking_fuel_master"
    "water_source_master"
    "household_item_master"
    "livestock_master"
    "ration_card_master"
    "health_scheme_master"
    "census_family_member"
    "census_occupation"
    "census_household_item"
    "census_livestock"
    "census_household"
)

for doctype in "${DOCTYPES[@]}"; do
    mkdir -p "$BASE_PATH/$doctype"
    touch "$BASE_PATH/$doctype/__init__.py"
    echo "  ✓ Created $doctype/"
done

echo ""
echo "Step 2: Generating master DocTypes..."

# Function to create a simple master DocType
create_simple_master() {
    local name=$1
    local code_field=$2
    local display_name=$3
    
    local folder=$(echo "$name" | tr '[:upper:]' '[:lower:]' | tr ' ' '_')
    local class_name=$(echo "$name" | sed 's/ //g')
    local name_field="${code_field}_name"
    
    # JSON file
    cat > "$BASE_PATH/$folder/$folder.json" << EOF
{
 "actions": [],
 "allow_rename": 1,
 "autoname": "field:${name_field}",
 "creation": "2026-02-18 10:00:00.000000",
 "doctype": "DocType",
 "engine": "InnoDB",
 "field_order": [
  "${name_field}",
  "${code_field}_code"
 ],
 "fields": [
  {
   "fieldname": "${name_field}",
   "fieldtype": "Data",
   "in_list_view": 1,
   "label": "${display_name} Name",
   "reqd": 1,
   "unique": 1
  },
  {
   "fieldname": "${code_field}_code",
   "fieldtype": "Int",
   "in_list_view": 1,
   "label": "${display_name} Code",
   "reqd": 1,
   "unique": 1
  }
 ],
 "index_web_pages_for_search": 1,
 "links": [],
 "modified": "2026-02-18 10:00:00.000000",
 "modified_by": "Administrator",
 "module": "Referral Management",
 "name": "$name",
 "naming_rule": "By fieldname",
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
 "sort_field": "${code_field}_code",
 "sort_order": "ASC",
 "states": [],
 "track_changes": 1,
 "quick_entry": 1
}
EOF

    # Python file
    cat > "$BASE_PATH/$folder/$folder.py" << EOF
# Copyright (c) 2026, SEARCH and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class ${class_name}(Document):
	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		${code_field}_code: DF.Int
		${name_field}: DF.Data

	pass
EOF
    
    echo "  ✓ Created $name"
}

# Create all simple masters
create_simple_master "Religion Master" "religion" "Religion"
create_simple_master "Marital Status Master" "status" "Status"
create_simple_master "Education Master" "education" "Education"
create_simple_master "Occupation Master" "occupation" "Occupation"
create_simple_master "Material Master" "material" "Material"
create_simple_master "Cooking Fuel Master" "fuel" "Fuel"
create_simple_master "Water Source Master" "source" "Source"
create_simple_master "Household Item Master" "item" "Item"
create_simple_master "Livestock Master" "animal" "Animal"
create_simple_master "Ration Card Master" "card" "Card"
create_simple_master "Health Scheme Master" "scheme" "Scheme"

echo ""
echo "Step 3: Creating Caste Master (with tribal flag)..."

cat > "$BASE_PATH/caste_master/caste_master.json" << 'EOF'
{
 "actions": [],
 "allow_rename": 1,
 "autoname": "field:caste_name",
 "creation": "2026-02-18 10:00:00.000000",
 "doctype": "DocType",
 "engine": "InnoDB",
 "field_order": [
  "caste_name",
  "caste_code",
  "is_tribal",
  "category"
 ],
 "fields": [
  {
   "fieldname": "caste_name",
   "fieldtype": "Data",
   "in_list_view": 1,
   "label": "Caste Name",
   "reqd": 1,
   "unique": 1
  },
  {
   "fieldname": "caste_code",
   "fieldtype": "Int",
   "in_list_view": 1,
   "label": "Caste Code",
   "reqd": 1,
   "unique": 1
  },
  {
   "default": "0",
   "fieldname": "is_tribal",
   "fieldtype": "Check",
   "in_list_view": 1,
   "label": "Is Tribal"
  },
  {
   "fieldname": "category",
   "fieldtype": "Data",
   "label": "Category"
  }
 ],
 "index_web_pages_for_search": 1,
 "links": [],
 "modified": "2026-02-18 10:00:00.000000",
 "modified_by": "Administrator",
 "module": "Referral Management",
 "name": "Caste Master",
 "naming_rule": "By fieldname",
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
 "sort_field": "caste_code",
 "sort_order": "ASC",
 "states": [],
 "track_changes": 1,
 "quick_entry": 1
}
EOF

cat > "$BASE_PATH/caste_master/caste_master.py" << 'EOF'
# Copyright (c) 2026, SEARCH and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class CasteMaster(Document):
	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		caste_code: DF.Int
		caste_name: DF.Data
		category: DF.Data | None
		is_tribal: DF.Check

	pass
EOF

echo "  ✓ Created Caste Master"

echo ""
echo "Step 4: Creating child table DocTypes..."

# Census Family Member
cat > "$BASE_PATH/census_family_member/census_family_member.json" << 'EOF'
{
 "actions": [],
 "creation": "2026-02-18 10:00:00.000000",
 "doctype": "DocType",
 "engine": "InnoDB",
 "field_order": [
  "identification_number",
  "member_name",
  "age",
  "gender",
  "birth_date",
  "birth_id_number",
  "demographics_section",
  "marital_status",
  "family_planning_operation",
  "education",
  "currently_studying",
  "migration_section",
  "date_in_migration",
  "date_out_migration",
  "date_of_death"
 ],
 "fields": [
  {
   "fieldname": "identification_number",
   "fieldtype": "Int",
   "in_list_view": 1,
   "label": "Identification Number",
   "reqd": 1
  },
  {
   "fieldname": "member_name",
   "fieldtype": "Data",
   "in_list_view": 1,
   "label": "Name",
   "reqd": 1
  },
  {
   "fieldname": "age",
   "fieldtype": "Int",
   "in_list_view": 1,
   "label": "Age (Years)",
   "reqd": 1
  },
  {
   "fieldname": "gender",
   "fieldtype": "Select",
   "in_list_view": 1,
   "label": "Gender",
   "options": "1=Male\n2=Female",
   "reqd": 1
  },
  {
   "fieldname": "birth_date",
   "fieldtype": "Date",
   "label": "Birth Date"
  },
  {
   "fieldname": "birth_id_number",
   "fieldtype": "Data",
   "label": "Birth ID Number"
  },
  {
   "fieldname": "demographics_section",
   "fieldtype": "Section Break",
   "label": "Demographics"
  },
  {
   "fieldname": "marital_status",
   "fieldtype": "Link",
   "label": "Marital Status",
   "options": "Marital Status Master"
  },
  {
   "fieldname": "family_planning_operation",
   "fieldtype": "Select",
   "label": "Family Planning Operation",
   "options": "\n0=No\n1=Yes\n2=No"
  },
  {
   "fieldname": "education",
   "fieldtype": "Link",
   "label": "Education Level",
   "options": "Education Master"
  },
  {
   "fieldname": "currently_studying",
   "fieldtype": "Select",
   "label": "Currently Reading/Writing",
   "options": "\n0=No\n1=Yes\n2=No"
  },
  {
   "fieldname": "migration_section",
   "fieldtype": "Section Break",
   "label": "Migration & Status"
  },
  {
   "fieldname": "date_in_migration",
   "fieldtype": "Date",
   "label": "Date of In-Migration to Home"
  },
  {
   "fieldname": "date_out_migration",
   "fieldtype": "Date",
   "label": "Date of Out-Migration from Home"
  },
  {
   "fieldname": "date_of_death",
   "fieldtype": "Date",
   "label": "Date of Death"
  }
 ],
 "index_web_pages_for_search": 1,
 "istable": 1,
 "links": [],
 "modified": "2026-02-18 10:00:00.000000",
 "modified_by": "Administrator",
 "module": "Referral Management",
 "name": "Census Family Member",
 "owner": "Administrator",
 "permissions": [],
 "sort_field": "creation",
 "sort_order": "ASC",
 "states": []
}
EOF

cat > "$BASE_PATH/census_family_member/census_family_member.py" << 'EOF'
# Copyright (c) 2026, SEARCH and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class CensusFamilyMember(Document):
	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		age: DF.Int
		birth_date: DF.Date | None
		birth_id_number: DF.Data | None
		currently_studying: DF.Literal["", "0=No", "1=Yes", "2=No"]
		date_in_migration: DF.Date | None
		date_of_death: DF.Date | None
		date_out_migration: DF.Date | None
		education: DF.Link | None
		family_planning_operation: DF.Literal["", "0=No", "1=Yes", "2=No"]
		gender: DF.Literal["1=Male", "2=Female"]
		identification_number: DF.Int
		marital_status: DF.Link | None
		member_name: DF.Data
		parent: DF.Data
		parentfield: DF.Data
		parenttype: DF.Data

	pass
EOF

echo "  ✓ Created Census Family Member"

# Census Occupation
cat > "$BASE_PATH/census_occupation/census_occupation.json" << 'EOF'
{
 "actions": [],
 "creation": "2026-02-18 10:00:00.000000",
 "doctype": "DocType",
 "engine": "InnoDB",
 "field_order": [
  "occupation_type",
  "occupation"
 ],
 "fields": [
  {
   "fieldname": "occupation_type",
   "fieldtype": "Select",
   "in_list_view": 1,
   "label": "Occupation Type",
   "options": "Main\nSecondary 1\nSecondary 2\nSecondary 3",
   "reqd": 1
  },
  {
   "fieldname": "occupation",
   "fieldtype": "Link",
   "in_list_view": 1,
   "label": "Occupation",
   "options": "Occupation Master",
   "reqd": 1
  }
 ],
 "index_web_pages_for_search": 1,
 "istable": 1,
 "links": [],
 "modified": "2026-02-18 10:00:00.000000",
 "modified_by": "Administrator",
 "module": "Referral Management",
 "name": "Census Occupation",
 "owner": "Administrator",
 "permissions": [],
 "sort_field": "creation",
 "sort_order": "ASC",
 "states": []
}
EOF

cat > "$BASE_PATH/census_occupation/census_occupation.py" << 'EOF'
# Copyright (c) 2026, SEARCH and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class CensusOccupation(Document):
	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		occupation: DF.Link
		occupation_type: DF.Literal["Main", "Secondary 1", "Secondary 2", "Secondary 3"]
		parent: DF.Data
		parentfield: DF.Data
		parenttype: DF.Data

	pass
EOF

echo "  ✓ Created Census Occupation"

# Census Household Item
cat > "$BASE_PATH/census_household_item/census_household_item.json" << 'EOF'
{
 "actions": [],
 "creation": "2026-02-18 10:00:00.000000",
 "doctype": "DocType",
 "engine": "InnoDB",
 "field_order": [
  "item"
 ],
 "fields": [
  {
   "fieldname": "item",
   "fieldtype": "Link",
   "in_list_view": 1,
   "label": "Household Item",
   "options": "Household Item Master",
   "reqd": 1
  }
 ],
 "index_web_pages_for_search": 1,
 "istable": 1,
 "links": [],
 "modified": "2026-02-18 10:00:00.000000",
 "modified_by": "Administrator",
 "module": "Referral Management",
 "name": "Census Household Item",
 "owner": "Administrator",
 "permissions": [],
 "sort_field": "creation",
 "sort_order": "ASC",
 "states": []
}
EOF

cat > "$BASE_PATH/census_household_item/census_household_item.py" << 'EOF'
# Copyright (c) 2026, SEARCH and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class CensusHouseholdItem(Document):
	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		item: DF.Link
		parent: DF.Data
		parentfield: DF.Data
		parenttype: DF.Data

	pass
EOF

echo "  ✓ Created Census Household Item"

# Census Livestock
cat > "$BASE_PATH/census_livestock/census_livestock.json" << 'EOF'
{
 "actions": [],
 "creation": "2026-02-18 10:00:00.000000",
 "doctype": "DocType",
 "engine": "InnoDB",
 "field_order": [
  "animal_type",
  "quantity"
 ],
 "fields": [
  {
   "fieldname": "animal_type",
   "fieldtype": "Link",
   "in_list_view": 1,
   "label": "Animal Type",
   "options": "Livestock Master",
   "reqd": 1
  },
  {
   "default": "1",
   "fieldname": "quantity",
   "fieldtype": "Int",
   "in_list_view": 1,
   "label": "Quantity"
  }
 ],
 "index_web_pages_for_search": 1,
 "istable": 1,
 "links": [],
 "modified": "2026-02-18 10:00:00.000000",
 "modified_by": "Administrator",
 "module": "Referral Management",
 "name": "Census Livestock",
 "owner": "Administrator",
 "permissions": [],
 "sort_field": "creation",
 "sort_order": "ASC",
 "states": []
}
EOF

cat > "$BASE_PATH/census_livestock/census_livestock.py" << 'EOF'
# Copyright (c) 2026, SEARCH and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class CensusLivestock(Document):
	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		animal_type: DF.Link
		parent: DF.Data
		parentfield: DF.Data
		parenttype: DF.Data
		quantity: DF.Int

	pass
EOF

echo "  ✓ Created Census Livestock"

echo ""
echo "Step 5: Creating main Census Household DocType..."

cat > "$BASE_PATH/census_household/census_household.json" << 'EOFMAIN'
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
  "wall_material_1",
  "wall_material_2",
  "wall_material_3",
  "roof_material_1",
  "roof_material_2",
  "roof_material_3",
  "column_break_housing",
  "floor_material_1",
  "floor_material_2",
  "floor_material_3",
  "electricity_connection",
  "house_ownership",
  "total_rooms",
  "separate_bathroom",
  "toilet_present",
  "toilet_usage",
  "facilities_section",
  "cooking_fuel_1",
  "cooking_fuel_2",
  "cooking_fuel_3",
  "external_kitchen",
  "drinking_water_source_1",
  "drinking_water_source_2",
  "drinking_water_source_3",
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
   "options": "\n0=No\n1=No\n2=Yes"
  },
  {
   "fieldname": "housing_section",
   "fieldtype": "Section Break",
   "label": "Housing Details"
  },
  {
   "fieldname": "wall_material_1",
   "fieldtype": "Link",
   "label": "Wall Material 1",
   "options": "Material Master"
  },
  {
   "fieldname": "wall_material_2",
   "fieldtype": "Link",
   "label": "Wall Material 2",
   "options": "Material Master"
  },
  {
   "fieldname": "wall_material_3",
   "fieldtype": "Link",
   "label": "Wall Material 3",
   "options": "Material Master"
  },
  {
   "fieldname": "roof_material_1",
   "fieldtype": "Link",
   "label": "Roof Material 1",
   "options": "Material Master"
  },
  {
   "fieldname": "roof_material_2",
   "fieldtype": "Link",
   "label": "Roof Material 2",
   "options": "Material Master"
  },
  {
   "fieldname": "roof_material_3",
   "fieldtype": "Link",
   "label": "Roof Material 3",
   "options": "Material Master"
  },
  {
   "fieldname": "column_break_housing",
   "fieldtype": "Column Break"
  },
  {
   "fieldname": "floor_material_1",
   "fieldtype": "Link",
   "label": "Floor Material 1",
   "options": "Material Master"
  },
  {
   "fieldname": "floor_material_2",
   "fieldtype": "Link",
   "label": "Floor Material 2",
   "options": "Material Master"
  },
  {
   "fieldname": "floor_material_3",
   "fieldtype": "Link",
   "label": "Floor Material 3",
   "options": "Material Master"
  },
  {
   "default": "2",
   "fieldname": "electricity_connection",
   "fieldtype": "Select",
   "label": "Electricity Connection",
   "options": "1=Yes\n2=No"
  },
  {
   "default": "2",
   "fieldname": "house_ownership",
   "fieldtype": "Select",
   "label": "House Ownership",
   "options": "1=Yes\n2=No"
  },
  {
   "fieldname": "total_rooms",
   "fieldtype": "Int",
   "label": "Total Rooms"
  },
  {
   "default": "2",
   "fieldname": "separate_bathroom",
   "fieldtype": "Select",
   "label": "Separate Bathroom",
   "options": "1=Yes\n2=No"
  },
  {
   "default": "2",
   "fieldname": "toilet_present",
   "fieldtype": "Select",
   "label": "Toilet Present",
   "options": "1=Yes\n2=No"
  },
  {
   "depends_on": "eval:doc.toilet_present=='1=Yes'",
   "fieldname": "toilet_usage",
   "fieldtype": "Select",
   "label": "Toilet Usage",
   "options": "0=No\n1=Yes\n2=No"
  },
  {
   "fieldname": "facilities_section",
   "fieldtype": "Section Break",
   "label": "Facilities"
  },
  {
   "fieldname": "cooking_fuel_1",
   "fieldtype": "Link",
   "label": "Cooking Fuel 1",
   "options": "Cooking Fuel Master"
  },
  {
   "fieldname": "cooking_fuel_2",
   "fieldtype": "Link",
   "label": "Cooking Fuel 2",
   "options": "Cooking Fuel Master"
  },
  {
   "fieldname": "cooking_fuel_3",
   "fieldtype": "Link",
   "label": "Cooking Fuel 3",
   "options": "Cooking Fuel Master"
  },
  {
   "default": "2",
   "fieldname": "external_kitchen",
   "fieldtype": "Select",
   "label": "External Kitchen",
   "options": "1=Yes\n2=No"
  },
  {
   "fieldname": "drinking_water_source_1",
   "fieldtype": "Link",
   "label": "Water Source 1",
   "options": "Water Source Master"
  },
  {
   "fieldname": "drinking_water_source_2",
   "fieldtype": "Link",
   "label": "Water Source 2",
   "options": "Water Source Master"
  },
  {
   "fieldname": "drinking_water_source_3",
   "fieldtype": "Link",
   "label": "Water Source 3",
   "options": "Water Source Master"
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
   "options": "1=Yes\n2=No"
  },
  {
   "depends_on": "eval:doc.bednet_available=='1=Yes'",
   "fieldname": "bednet_usage",
   "fieldtype": "Select",
   "label": "Bednet Usage",
   "options": "0=No\n1=Yes\n2=No"
  },
  {
   "depends_on": "eval:doc.bednet_available=='1=Yes'",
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
   "options": "0=No\n1=Yes\n2=No"
  },
  {
   "depends_on": "eval:doc.cowshed_present=='1=Yes'",
   "fieldname": "cowshed_location",
   "fieldtype": "Select",
   "label": "Cowshed Location",
   "options": "0=No\n1=Inside\n2=Outside"
  }
 ],
 "index_web_pages_for_search": 1,
 "links": [],
 "modified": "2026-02-18 10:00:00.000000",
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

cat > "$BASE_PATH/census_household/census_household.py" << 'EOFMAINPY'
# Copyright (c) 2026, SEARCH and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class CensusHousehold(Document):
	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from census_family_member import CensusFamilyMember
		from census_household_item import CensusHouseholdItem
		from census_livestock import CensusLivestock
		from census_occupation import CensusOccupation
		from frappe.types import DF

		bednet_available: DF.Literal["1=Yes", "2=No"]
		bednet_usage: DF.Literal["0=No", "1=Yes", "2=No"]
		caste_of_head: DF.Link | None
		cooking_fuel_1: DF.Link | None
		cooking_fuel_2: DF.Link | None
		cooking_fuel_3: DF.Link | None
		cowshed_location: DF.Literal["0=No", "1=Inside", "2=Outside"]
		cowshed_present: DF.Literal["0=No", "1=Yes", "2=No"]
		dev: DF.Int
		drinking_water_source_1: DF.Link | None
		drinking_water_source_2: DF.Link | None
		drinking_water_source_3: DF.Link | None
		dry_land_acre: DF.Float
		dry_land_guntha: DF.Float
		electricity_connection: DF.Literal["1=Yes", "2=No"]
		external_kitchen: DF.Literal["1=Yes", "2=No"]
		family_members: DF.Table[CensusFamilyMember]
		family_number: DF.Int
		floor_material_1: DF.Link | None
		floor_material_2: DF.Link | None
		floor_material_3: DF.Link | None
		health_scheme_card: DF.Link | None
		house_number: DF.Int
		house_ownership: DF.Literal["1=Yes", "2=No"]
		household_items: DF.Table[CensusHouseholdItem]
		livestock: DF.Table[CensusLivestock]
		mobile_number: DF.Data | None
		occupations: DF.Table[CensusOccupation]
		old_family_number: DF.Data | None
		old_household_number: DF.Data | None
		ration_card: DF.Link | None
		register_page_number: DF.Int
		religion_of_head: DF.Link | None
		roof_material_1: DF.Link | None
		roof_material_2: DF.Link | None
		roof_material_3: DF.Link | None
		separate_bathroom: DF.Literal["1=Yes", "2=No"]
		toilet_present: DF.Literal["1=Yes", "2=No"]
		toilet_usage: DF.Literal["0=No", "1=Yes", "2=No"]
		total_beds: DF.Int
		total_bednets: DF.Int
		total_family_members: DF.Int
		total_rooms: DF.Int
		village: DF.Link | None
		village_number: DF.Int
		wall_material_1: DF.Link | None
		wall_material_2: DF.Link | None
		wall_material_3: DF.Link | None
		well_in_farm: DF.Literal["", "0=No", "1=No", "2=Yes"]
		wet_land_acre: DF.Float
		wet_land_guntha: DF.Float

	def validate(self):
		"""Validate family member count matches child table"""
		if self.family_members:
			actual_count = len(self.family_members)
			if self.total_family_members != actual_count:
				frappe.msgprint(f"Warning: Total family members ({self.total_family_members}) doesn't match actual count ({actual_count})")
EOFMAINPY

echo "  ✓ Created Census Household"

echo ""
echo "=========================================="
echo "✅ SUCCESS!"
echo "=========================================="
echo ""
echo "All census DocTypes have been created at:"
echo "$BASE_PATH"
echo ""
echo "Next steps:"
echo "1. cd <your-bench>"
echo "2. bench --site referral-management.local migrate"
echo "3. Import master data (see MASTER_DOCTYPES.md)"
echo ""
echo "DocTypes created:"
echo "  - 12 Master DocTypes (Caste, Religion, Education, etc.)"
echo "  - 4 Child Tables (Family Member, Occupation, Items, Livestock)"
echo "  - 1 Main DocType (Census Household)"
echo ""
echo "Total: 17 DocTypes ready to use!"
echo ""
