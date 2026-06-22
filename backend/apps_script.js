/**
 * Velora Hotel Google Sheets Automation Script
 * Paste this code into the Apps Script editor (Extensions -> Apps Script)
 * in your Google Spreadsheet.
 */

// Configure your FastAPI API Endpoint URL here
var BACKEND_URL = "https://your-railway-app-url.railway.app"; // Change this to your deployed API URL

/**
 * Triggered automatically when any cell in the spreadsheet is modified.
 */
function onEdit(e) {
  var range = e.range;
  var sheet = range.getSheet();
  var sheetName = sheet.getName();
  
  // Track changes only in the "Rooms" worksheet
  if (sheetName !== "Rooms") {
    return;
  }
  
  var row = range.getRow();
  var column = range.getColumn();
  
  // Header row is ignored
  if (row === 1) {
    return;
  }
  
  // We monitor the "Status" column (Column 4)
  // Columns: 1: Room Number, 2: Room Type, 3: Price, 4: Status, 5: Description, 6: Image URL
  if (column === 4) {
    var statusValue = range.getValue();
    var roomNumber = sheet.getRange(row, 1).getValue(); // Get Room Number from Column 1
    
    // Auto-update Timestamp or Status Logs (optional sheet logging)
    Logger.log("Room " + roomNumber + " status edited to: " + statusValue);
    
    // Call FastAPI invalidation webhook
    notifyBackend(roomNumber, statusValue);
  }
}

/**
 * Sends a webhook post request to FastAPI backend notifying status changes.
 */
function notifyBackend(roomNumber, status) {
  var url = BACKEND_URL + "/api/webhook/rooms-update";
  
  var payload = {
    "room_number": roomNumber.toString(),
    "status": status,
    "timestamp": new Date().toISOString()
  };
  
  var options = {
    "method": "post",
    "contentType": "application/json",
    "payload": JSON.stringify(payload),
    "muteHttpExceptions": true
  };
  
  try {
    var response = UrlFetchApp.fetch(url, options);
    Logger.log("Backend notified. Response code: " + response.getResponseCode());
  } catch (error) {
    Logger.log("Error notifying backend: " + error.toString());
  }
}
