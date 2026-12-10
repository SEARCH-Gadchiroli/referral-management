#!/bin/bash

# Village Information System - Complete Setup Script
# This script creates all DocTypes needed for village-level data collection

BASE_PATH="${BASE_PATH:-$(cd "$(dirname "$0")" && pwd)/referral/referral_management/doctype}"

echo "=========================================="
echo "Village Information System Generator"
echo "=========================================="
echo ""
echo "This will create 7 DocTypes:"
echo "  - 4 Master DocTypes"
echo "  - 2 Child Tables"
echo "  - 1 Main DocType (Village Profile)"
echo ""
echo "Base path: $BASE_PATH"
echo ""

# Create all directories
echo "Step 1: Creating directories..."

DOCTYPES=(
    "day_of_week_master"
    "mobile_network_master"
    "road_type_master"
    "personnel_role_master"
    "village_key_personnel"
    "village_mobile_networks"
    "village_profile"
)

for doctype in "${DOCTYPES[@]}"; do
    mkdir -p "$BASE_PATH/$doctype"
    touch "$BASE_PATH/$doctype/__init__.py"
    echo "  ✓ Created $doctype/"
done

echo ""
echo "Step 2: Creating Master DocTypes..."

###########################################
# Day of Week Master
###########################################
cat > "$BASE_PATH/day_of_week_master/day_of_week_master.json" << 'EOF'
{
 "actions": [],
 "allow_rename": 1,
 "autoname": "field:day_name",
 "creation": "2026-02-20 10:00:00.000000",
 "doctype": "DocType",
 "engine": "InnoDB",
 "field_order": [
  "day_name",
  "day_code"
 ],
 "fields": [
  {
   "fieldname": "day_name",
   "fieldtype": "Data",
   "in_list_view": 1,
   "label": "Day Name",
   "reqd": 1,
   "unique": 1
  },
  {
   "fieldname": "day_code",
   "fieldtype": "Int",
   "in_list_view": 1,
   "label": "Day Code",
   "reqd": 1,
   "unique": 1
  }
 ],
 "index_web_pages_for_search": 1,
 "links": [],
 "modified": "2026-02-20 10:00:00.000000",
 "modified_by": "Administrator",
 "module": "Referral Management",
 "name": "Day of Week Master",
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
 "sort_field": "day_code",
 "sort_order": "ASC",
 "states": [],
 "track_changes": 1,
 "quick_entry": 1
}
EOF

cat > "$BASE_PATH/day_of_week_master/day_of_week_master.py" << 'EOF'
# Copyright (c) 2026, SEARCH and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class DayofWeekMaster(Document):
	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		day_code: DF.Int
		day_name: DF.Data

	pass
EOF

echo "  ✓ Created Day of Week Master"

###########################################
# Mobile Network Master
###########################################
cat > "$BASE_PATH/mobile_network_master/mobile_network_master.json" << 'EOF'
{
 "actions": [],
 "allow_rename": 1,
 "autoname": "field:network_name",
 "creation": "2026-02-20 10:00:00.000000",
 "doctype": "DocType",
 "engine": "InnoDB",
 "field_order": [
  "network_name",
  "network_code"
 ],
 "fields": [
  {
   "fieldname": "network_name",
   "fieldtype": "Data",
   "in_list_view": 1,
   "label": "Network Name",
   "reqd": 1,
   "unique": 1
  },
  {
   "fieldname": "network_code",
   "fieldtype": "Int",
   "in_list_view": 1,
   "label": "Network Code",
   "reqd": 1,
   "unique": 1
  }
 ],
 "index_web_pages_for_search": 1,
 "links": [],
 "modified": "2026-02-20 10:00:00.000000",
 "modified_by": "Administrator",
 "module": "Referral Management",
 "name": "Mobile Network Master",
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
 "sort_field": "network_code",
 "sort_order": "ASC",
 "states": [],
 "track_changes": 1,
 "quick_entry": 1
}
EOF

cat > "$BASE_PATH/mobile_network_master/mobile_network_master.py" << 'EOF'
# Copyright (c) 2026, SEARCH and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class MobileNetworkMaster(Document):
	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		network_code: DF.Int
		network_name: DF.Data

	pass
EOF

echo "  ✓ Created Mobile Network Master"

###########################################
# Road Type Master
###########################################
cat > "$BASE_PATH/road_type_master/road_type_master.json" << 'EOF'
{
 "actions": [],
 "allow_rename": 1,
 "autoname": "field:road_type_name",
 "creation": "2026-02-20 10:00:00.000000",
 "doctype": "DocType",
 "engine": "InnoDB",
 "field_order": [
  "road_type_name",
  "road_type_code"
 ],
 "fields": [
  {
   "fieldname": "road_type_name",
   "fieldtype": "Data",
   "in_list_view": 1,
   "label": "Road Type Name",
   "reqd": 1,
   "unique": 1
  },
  {
   "fieldname": "road_type_code",
   "fieldtype": "Int",
   "in_list_view": 1,
   "label": "Road Type Code",
   "reqd": 1,
   "unique": 1
  }
 ],
 "index_web_pages_for_search": 1,
 "links": [],
 "modified": "2026-02-20 10:00:00.000000",
 "modified_by": "Administrator",
 "module": "Referral Management",
 "name": "Road Type Master",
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
 "sort_field": "road_type_code",
 "sort_order": "ASC",
 "states": [],
 "track_changes": 1,
 "quick_entry": 1
}
EOF

cat > "$BASE_PATH/road_type_master/road_type_master.py" << 'EOF'
# Copyright (c) 2026, SEARCH and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class RoadTypeMaster(Document):
	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		road_type_code: DF.Int
		road_type_name: DF.Data

	pass
EOF

echo "  ✓ Created Road Type Master"

###########################################
# Personnel Role Master
###########################################
cat > "$BASE_PATH/personnel_role_master/personnel_role_master.json" << 'EOF'
{
 "actions": [],
 "allow_rename": 1,
 "autoname": "field:role_name",
 "creation": "2026-02-20 10:00:00.000000",
 "doctype": "DocType",
 "engine": "InnoDB",
 "field_order": [
  "role_name",
  "role_code",
  "description"
 ],
 "fields": [
  {
   "fieldname": "role_name",
   "fieldtype": "Data",
   "in_list_view": 1,
   "label": "Role Name",
   "reqd": 1,
   "unique": 1
  },
  {
   "fieldname": "role_code",
   "fieldtype": "Int",
   "in_list_view": 1,
   "label": "Role Code",
   "reqd": 1,
   "unique": 1
  },
  {
   "fieldname": "description",
   "fieldtype": "Small Text",
   "label": "Description"
  }
 ],
 "index_web_pages_for_search": 1,
 "links": [],
 "modified": "2026-02-20 10:00:00.000000",
 "modified_by": "Administrator",
 "module": "Referral Management",
 "name": "Personnel Role Master",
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
 "sort_field": "role_code",
 "sort_order": "ASC",
 "states": [],
 "track_changes": 1,
 "quick_entry": 1
}
EOF

cat > "$BASE_PATH/personnel_role_master/personnel_role_master.py" << 'EOF'
# Copyright (c) 2026, SEARCH and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class PersonnelRoleMaster(Document):
	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		description: DF.SmallText | None
		role_code: DF.Int
		role_name: DF.Data

	pass
EOF

echo "  ✓ Created Personnel Role Master"

echo ""
echo "Step 3: Creating Child Table DocTypes..."

###########################################
# Village Key Personnel (Child Table)
###########################################
cat > "$BASE_PATH/village_key_personnel/village_key_personnel.json" << 'EOF'
{
 "actions": [],
 "creation": "2026-02-20 10:00:00.000000",
 "doctype": "DocType",
 "engine": "InnoDB",
 "field_order": [
  "role",
  "person_name",
  "mobile_number"
 ],
 "fields": [
  {
   "fieldname": "role",
   "fieldtype": "Link",
   "in_list_view": 1,
   "label": "Role",
   "options": "Personnel Role Master",
   "reqd": 1
  },
  {
   "fieldname": "person_name",
   "fieldtype": "Data",
   "in_list_view": 1,
   "label": "Person Name"
  },
  {
   "fieldname": "mobile_number",
   "fieldtype": "Data",
   "in_list_view": 1,
   "label": "Mobile Number"
  }
 ],
 "index_web_pages_for_search": 1,
 "istable": 1,
 "links": [],
 "modified": "2026-02-20 10:00:00.000000",
 "modified_by": "Administrator",
 "module": "Referral Management",
 "name": "Village Key Personnel",
 "owner": "Administrator",
 "permissions": [],
 "sort_field": "creation",
 "sort_order": "ASC",
 "states": []
}
EOF

cat > "$BASE_PATH/village_key_personnel/village_key_personnel.py" << 'EOF'
# Copyright (c) 2026, SEARCH and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class VillageKeyPersonnel(Document):
	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		mobile_number: DF.Data | None
		parent: DF.Data
		parentfield: DF.Data
		parenttype: DF.Data
		person_name: DF.Data | None
		role: DF.Link

	pass
EOF

echo "  ✓ Created Village Key Personnel (Child Table)"

###########################################
# Village Mobile Networks (Child Table)
###########################################
cat > "$BASE_PATH/village_mobile_networks/village_mobile_networks.json" << 'EOF'
{
 "actions": [],
 "creation": "2026-02-20 10:00:00.000000",
 "doctype": "DocType",
 "engine": "InnoDB",
 "field_order": [
  "network"
 ],
 "fields": [
  {
   "fieldname": "network",
   "fieldtype": "Link",
   "in_list_view": 1,
   "label": "Network",
   "options": "Mobile Network Master",
   "reqd": 1
  }
 ],
 "index_web_pages_for_search": 1,
 "istable": 1,
 "links": [],
 "modified": "2026-02-20 10:00:00.000000",
 "modified_by": "Administrator",
 "module": "Referral Management",
 "name": "Village Mobile Networks",
 "owner": "Administrator",
 "permissions": [],
 "sort_field": "creation",
 "sort_order": "ASC",
 "states": []
}
EOF

cat > "$BASE_PATH/village_mobile_networks/village_mobile_networks.py" << 'EOF'
# Copyright (c) 2026, SEARCH and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class VillageMobileNetworks(Document):
	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		network: DF.Link
		parent: DF.Data
		parentfield: DF.Data
		parenttype: DF.Data

	pass
EOF

echo "  ✓ Created Village Mobile Networks (Child Table)"

echo ""
echo "Step 4: Creating Main DocType (Village Profile)..."

###########################################
# Village Profile (Main DocType)
###########################################
cat > "$BASE_PATH/village_profile/village_profile.json" << 'EOFMAIN'
{
 "actions": [],
 "allow_rename": 1,
 "autoname": "field:village_name",
 "creation": "2026-02-20 10:00:00.000000",
 "doctype": "DocType",
 "engine": "InnoDB",
 "field_order": [
  "identification_section",
  "serial_number",
  "village_number",
  "village_name",
  "gram_panchayat",
  "column_break_id",
  "state",
  "district",
  "taluka",
  "distances_section",
  "distance_from_search",
  "distance_from_district_hospital",
  "transportation_section",
  "st_bus_available",
  "st_bus_distance_if_no",
  "roads_asphalt_cement",
  "infrastructure_section",
  "water_tank",
  "anganwadi_center",
  "subcenter",
  "phc_available",
  "column_break_infra",
  "school_available",
  "school_class_level",
  "drains_constructed",
  "sewage_accumulation",
  "markets_commerce_section",
  "weekly_market_village",
  "weekly_market_day",
  "bank_branch",
  "bank_distance_if_no",
  "column_break_commerce",
  "private_clinic",
  "kirana_shops_count",
  "paan_shops_count",
  "ration_shop_pds",
  "connectivity_section",
  "mobile_networks",
  "administrative_section",
  "distance_to_gram_panchayat",
  "distance_to_police_station",
  "women_self_help_groups",
  "key_personnel_section",
  "key_personnel"
 ],
 "fields": [
  {
   "fieldname": "identification_section",
   "fieldtype": "Section Break",
   "label": "Village Identification"
  },
  {
   "fieldname": "serial_number",
   "fieldtype": "Int",
   "label": "Serial Number"
  },
  {
   "fieldname": "village_number",
   "fieldtype": "Int",
   "in_list_view": 1,
   "label": "Village Number",
   "reqd": 1,
   "unique": 1
  },
  {
   "fieldname": "village_name",
   "fieldtype": "Data",
   "in_list_view": 1,
   "label": "Village Name",
   "reqd": 1,
   "unique": 1
  },
  {
   "fieldname": "gram_panchayat",
   "fieldtype": "Data",
   "label": "Gram Panchayat"
  },
  {
   "fieldname": "column_break_id",
   "fieldtype": "Column Break"
  },
  {
   "fieldname": "state",
   "fieldtype": "Link",
   "label": "State",
   "options": "State"
  },
  {
   "fieldname": "district",
   "fieldtype": "Link",
   "label": "District",
   "options": "District"
  },
  {
   "fieldname": "taluka",
   "fieldtype": "Link",
   "label": "Taluka",
   "options": "Taluka"
  },
  {
   "fieldname": "distances_section",
   "fieldtype": "Section Break",
   "label": "Distances"
  },
  {
   "fieldname": "distance_from_search",
   "fieldtype": "Float",
   "label": "Distance from SEARCH (km)",
   "precision": "2"
  },
  {
   "fieldname": "distance_from_district_hospital",
   "fieldtype": "Float",
   "label": "Distance from District Hospital (km)",
   "precision": "2"
  },
  {
   "fieldname": "transportation_section",
   "fieldtype": "Section Break",
   "label": "Transportation"
  },
  {
   "default": "2",
   "fieldname": "st_bus_available",
   "fieldtype": "Select",
   "label": "ST Bus Available",
   "options": "1=Yes\n2=No"
  },
  {
   "depends_on": "eval:doc.st_bus_available=='2=No'",
   "fieldname": "st_bus_distance_if_no",
   "fieldtype": "Float",
   "label": "Distance to Nearest Bus Stop (km)",
   "precision": "2"
  },
  {
   "default": "2",
   "fieldname": "roads_asphalt_cement",
   "fieldtype": "Select",
   "label": "Roads Asphalt/Cement",
   "options": "1=Yes\n2=No"
  },
  {
   "fieldname": "infrastructure_section",
   "fieldtype": "Section Break",
   "label": "Infrastructure"
  },
  {
   "default": "2",
   "fieldname": "water_tank",
   "fieldtype": "Select",
   "label": "Water Tank",
   "options": "1=Yes\n2=No"
  },
  {
   "default": "2",
   "fieldname": "anganwadi_center",
   "fieldtype": "Select",
   "label": "Anganwadi Center",
   "options": "1=Yes\n2=No"
  },
  {
   "default": "2",
   "fieldname": "subcenter",
   "fieldtype": "Select",
   "label": "Sub-center",
   "options": "1=Yes\n2=No"
  },
  {
   "default": "2",
   "fieldname": "phc_available",
   "fieldtype": "Select",
   "in_list_view": 1,
   "label": "PHC Available",
   "options": "1=Yes\n2=No"
  },
  {
   "fieldname": "column_break_infra",
   "fieldtype": "Column Break"
  },
  {
   "default": "2",
   "fieldname": "school_available",
   "fieldtype": "Select",
   "label": "School Available",
   "options": "1=Yes\n2=No"
  },
  {
   "depends_on": "eval:doc.school_available=='1=Yes'",
   "fieldname": "school_class_level",
   "fieldtype": "Int",
   "label": "School Class Level (1-12)"
  },
  {
   "default": "2",
   "fieldname": "drains_constructed",
   "fieldtype": "Select",
   "label": "Drains Constructed",
   "options": "1=Yes\n2=No"
  },
  {
   "depends_on": "eval:doc.drains_constructed=='1=Yes'",
   "default": "2",
   "fieldname": "sewage_accumulation",
   "fieldtype": "Select",
   "label": "Sewage Accumulation",
   "options": "1=Yes\n2=No"
  },
  {
   "fieldname": "markets_commerce_section",
   "fieldtype": "Section Break",
   "label": "Markets & Commerce"
  },
  {
   "fieldname": "weekly_market_village",
   "fieldtype": "Data",
   "label": "Weekly Market Village"
  },
  {
   "fieldname": "weekly_market_day",
   "fieldtype": "Link",
   "label": "Weekly Market Day",
   "options": "Day of Week Master"
  },
  {
   "default": "2",
   "fieldname": "bank_branch",
   "fieldtype": "Select",
   "label": "Bank Branch",
   "options": "1=Yes\n2=No"
  },
  {
   "depends_on": "eval:doc.bank_branch=='2=No'",
   "fieldname": "bank_distance_if_no",
   "fieldtype": "Float",
   "label": "Distance to Nearest Bank (km)",
   "precision": "2"
  },
  {
   "fieldname": "column_break_commerce",
   "fieldtype": "Column Break"
  },
  {
   "default": "2",
   "fieldname": "private_clinic",
   "fieldtype": "Select",
   "label": "Private Clinic",
   "options": "1=Yes\n2=No"
  },
  {
   "fieldname": "kirana_shops_count",
   "fieldtype": "Int",
   "label": "Kirana Shops Count"
  },
  {
   "fieldname": "paan_shops_count",
   "fieldtype": "Int",
   "label": "Paan Shops Count"
  },
  {
   "default": "2",
   "fieldname": "ration_shop_pds",
   "fieldtype": "Select",
   "label": "Ration Shop (PDS)",
   "options": "1=Yes\n2=No"
  },
  {
   "collapsible": 1,
   "fieldname": "connectivity_section",
   "fieldtype": "Section Break",
   "label": "Connectivity"
  },
  {
   "fieldname": "mobile_networks",
   "fieldtype": "Table",
   "label": "Mobile Networks",
   "options": "Village Mobile Networks"
  },
  {
   "collapsible": 1,
   "fieldname": "administrative_section",
   "fieldtype": "Section Break",
   "label": "Administrative"
  },
  {
   "fieldname": "distance_to_gram_panchayat",
   "fieldtype": "Float",
   "label": "Distance to Gram Panchayat (km)",
   "precision": "2"
  },
  {
   "fieldname": "distance_to_police_station",
   "fieldtype": "Float",
   "label": "Distance to Police Station (km)",
   "precision": "2"
  },
  {
   "default": "2",
   "fieldname": "women_self_help_groups",
   "fieldtype": "Select",
   "label": "Women's Self-Help Groups",
   "options": "1=Yes\n2=No"
  },
  {
   "collapsible": 1,
   "fieldname": "key_personnel_section",
   "fieldtype": "Section Break",
   "label": "Key Personnel"
  },
  {
   "fieldname": "key_personnel",
   "fieldtype": "Table",
   "label": "Key Personnel",
   "options": "Village Key Personnel"
  }
 ],
 "index_web_pages_for_search": 1,
 "links": [],
 "modified": "2026-02-20 10:00:00.000000",
 "modified_by": "Administrator",
 "module": "Referral Management",
 "name": "Village Profile",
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
 "sort_field": "village_number",
 "sort_order": "ASC",
 "states": [],
 "track_changes": 1,
 "track_seen": 1
}
EOFMAIN

cat > "$BASE_PATH/village_profile/village_profile.py" << 'EOFMAINPY'
# Copyright (c) 2026, SEARCH and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class VillageProfile(Document):
	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from village_key_personnel import VillageKeyPersonnel
		from village_mobile_networks import VillageMobileNetworks
		from frappe.types import DF

		anganwadi_center: DF.Literal["1=Yes", "2=No"]
		bank_branch: DF.Literal["1=Yes", "2=No"]
		bank_distance_if_no: DF.Float
		distance_from_district_hospital: DF.Float
		distance_from_search: DF.Float
		distance_to_gram_panchayat: DF.Float
		distance_to_police_station: DF.Float
		district: DF.Link | None
		drains_constructed: DF.Literal["1=Yes", "2=No"]
		gram_panchayat: DF.Data | None
		key_personnel: DF.Table[VillageKeyPersonnel]
		kirana_shops_count: DF.Int
		mobile_networks: DF.Table[VillageMobileNetworks]
		paan_shops_count: DF.Int
		phc_available: DF.Literal["1=Yes", "2=No"]
		private_clinic: DF.Literal["1=Yes", "2=No"]
		ration_shop_pds: DF.Literal["1=Yes", "2=No"]
		roads_asphalt_cement: DF.Literal["1=Yes", "2=No"]
		school_available: DF.Literal["1=Yes", "2=No"]
		school_class_level: DF.Int
		serial_number: DF.Int
		sewage_accumulation: DF.Literal["1=Yes", "2=No"]
		st_bus_available: DF.Literal["1=Yes", "2=No"]
		st_bus_distance_if_no: DF.Float
		state: DF.Link | None
		subcenter: DF.Literal["1=Yes", "2=No"]
		taluka: DF.Link | None
		village_name: DF.Data
		village_number: DF.Int
		water_tank: DF.Literal["1=Yes", "2=No"]
		weekly_market_day: DF.Link | None
		weekly_market_village: DF.Data | None
		women_self_help_groups: DF.Literal["1=Yes", "2=No"]

	def validate(self):
		"""Validate data and auto-fetch state from district if needed"""
		if self.district and not self.state:
			district_doc = frappe.get_doc("District", self.district)
			self.state = district_doc.state
EOFMAINPY

echo "  ✓ Created Village Profile"

echo ""
echo "=========================================="
echo "✅ SUCCESS!"
echo "=========================================="
echo ""
echo "All village DocTypes have been created at:"
echo "$BASE_PATH"
echo ""
echo "Next steps:"
echo "1. cd <your-bench>"
echo "2. bench --site referral-management.local clear-cache"
echo "3. bench --site referral-management.local migrate"
echo "4. Import master data (see village_master_data_import.csv files)"
echo ""
echo "DocTypes created:"
echo "  ✓ Day of Week Master"
echo "  ✓ Mobile Network Master"
echo "  ✓ Road Type Master"
echo "  ✓ Personnel Role Master"
echo "  ✓ Village Key Personnel (child)"
echo "  ✓ Village Mobile Networks (child)"
echo "  ✓ Village Profile (main)"
echo ""
echo "Total: 7 DocTypes ready to use!"
echo ""
