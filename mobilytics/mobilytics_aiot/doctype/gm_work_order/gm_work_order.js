// Copyright (c) 2024, pibiCo and contributors
// For license information, please see license.txt

frappe.ui.form.on('GM Work Order', {
	refresh: function(frm) {
    frm.fields_dict['assets_to_review'].grid.get_field('asset').get_query = function() {
      return {
        filters: {
          'project': frm.doc.project
        }
      };
    };
	  frm.fields_dict['assets_to_review'].grid.get_field('inspection_log').get_query = function(doc, cdt, cdn) {
      var child = locals[cdt][cdn]; // Get the current child document
      if (child.asset) {
        return {
          filters: {
            'project': frm.doc.project, // Filter by the parent project
            'asset': child.asset // Filter by the selected asset in the current child row
          }
        };
      } else {
        // If 'asset' is not filled, return a query that matches no results
        return {
          filters: {
            'project': frm.doc.project
          }
        };
      }  
    };
    frm.add_custom_button(__('Fill Assets'), function() {
      // Make sure there's a project selected
      if (!frm.doc.project) {
        frappe.msgprint(__('Please select a project first.'));
        return;
      }
      // Fetch assets linked to the selected project
      frappe.db.get_list('GM Asset', {
        fields: ['name'], // Adjust the fields based on what you need
        filters: {
          'project': frm.doc.project
        },
        limit: 3000
      }).then(assets => {
        if (assets.length > 0) {
          // Clear existing rows in the child table
          frm.clear_table('assets_to_review');
          // Populate the child table with fetched assets
          assets.forEach(asset => {
            const child = frm.add_child('assets_to_review');
            child.asset = asset.name; // Assuming 'asset' is the field for linking the Asset doctype
            child.asset_name = asset.asset_name; // Optional, for display purposes
            child.location = asset.location; // Optional, adjust based on your needs
          });
          // Refresh the child table section to show the new rows
          frm.refresh_field('assets_to_review');
        } else {
          frappe.msgprint(__('No assets found for this project.'));
        }
      });
    });
  },
  maintenance_type: function(frm) {
    let abbreviation = frm.doc.abbreviation;
    // Count existing "GM Work Order" records with the abbreviation prefix
    frappe.db.get_list('GM Work Order', {
      fields: ['name', 'work_order_number'],
      filters: { 
        'work_order_number': ['like', abbreviation + '%'] 
      },
      order_by: 'name desc'
    }).then(records => {
      if (records && records.length > 0) {
        // Extract and parse all numbers from the work_order_number field
        let numbers = records.map(record => {
          return parseInt(record.work_order_number.replace(abbreviation, '')) || 0;
        });
                
        // Find the maximum number
        let maxNumber = Math.max(...numbers);
                
        // Increment to get the next number
        let nextNumber = maxNumber + 1;
                
        // Ensure the next number is formatted as a 9-digit string
        let formattedNumber = nextNumber.toString().padStart(9, '0');
                
        // Construct the new work order number
        let workOrderNumber = abbreviation + formattedNumber;
                
        // Set the new work order number in the form
        frm.set_value('work_order_number', workOrderNumber);
      } else {
        // If no records are found, start numbering from 1
        let startingNumber = '000000001';
        let workOrderNumber = abbreviation + startingNumber;
        frm.set_value('work_order_number', workOrderNumber);
      }
    });
  },
  responsible: function(frm) {
    if (frm.doc.responsible) {
      frm.set_value('work_status', 'Assigned');
      frm.refresh_field('work_status');
    }
  }
});