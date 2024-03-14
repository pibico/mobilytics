// Copyright (c) 2024, pibiCo and contributors
// For license information, please see license.txt

frappe.ui.form.on('GM Work Order', {
	// refresh: function(frm) {

	// },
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
  }
});
