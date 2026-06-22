# Velora Hotel Database & AppSheet Setup Guide

This guide details the step-by-step setup for Google Sheets, Apps Script, and AppSheet integrations.

---

## 1. Google Sheets Setup

### Step 1: Create Spreadsheet
1. Go to [Google Sheets](https://sheets.google.com).
2. Create a new blank spreadsheet.
3. Rename the spreadsheet to exactly: **`Velora Hotel Database`** (or match whatever is in your `.env` file for `GOOGLE_SHEET_NAME`).

### Step 2: Structure the Worksheets
Create three sheets (tabs) at the bottom and add the exact column headers on Row 1:

#### Tab 1: `Users`
| Column A | Column B | Column C | Column D | Column E | Column F |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Telegram ID** | **Language** | **Full Name** | **Phone Number** | **Username** | **Created At** |

#### Tab 2: `Rooms`
| Column A | Column B | Column C | Column D | Column E | Column F |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Room Number** | **Room Type** | **Price** | **Status** | **Description** | **Image URL** |

*Note: Populate with a few initial rooms to start (e.g., Room `101`, Status `Available`, Price `150`).*

#### Tab 3: `Bookings`
| Column A | Column B | Column C | Column D | Column E | Column F | Column G | Column H |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Booking ID** | **User ID** | **Room Number** | **Days** | **Total Price** | **Receipt URL** | **Status** | **Created At** |

---

## 2. Google Cloud Service Account Setup
To allow FastAPI to connect to your Google Spreadsheet without oauth login prompts:

1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
2. Create a new project named `Velora Hotel`.
3. Enable the **Google Drive API** and **Google Sheets API** via **APIs & Services -> Library**.
4. Go to **APIs & Services -> Credentials** and click **Create Credentials -> Service Account**.
5. Give it a name (e.g., `velora-db-client`), click **Create and Continue**, and select **Owner** or **Editor** role.
6. Click on the created service account email under the list, go to the **Keys** tab, click **Add Key -> Create New Key**, select **JSON**, and download the file.
7. Rename this downloaded file to **`sheets_creds.json`** and place it in the `backend/` directory of your project.
8. **CRITICAL STEP**: Open your Google Spreadsheet and click the **Share** button. Add the Service Account Email address (e.g., `velora-db-client@your-project.iam.gserviceaccount.com`) as an **Editor** and click **Send**.

---

## 3. Apps Script Setup
To trigger backend cache invalidation when sheets are edited manually:

1. In your Google Spreadsheet, click **Extensions -> Apps Script**.
2. Clear any default code in `Code.gs`.
3. Copy the contents of `backend/apps_script.js` from this repository and paste it into the editor.
4. Replace `var BACKEND_URL = "..."` with your deployed Railway backend URL (e.g., `https://velora-hotel-production.up.railway.app`).
5. Click the Save icon (floppy disk).
6. Test it by running `onEdit` or editing a status in the `Rooms` sheet. It will run in the background.

---

## 4. AppSheet Mobile App Setup
AppSheet lets hotel staff manage room statuses and bookings from a custom mobile app.

### Step 1: Create App from Sheet
1. In your Google Spreadsheet, click **Extensions -> AppSheet -> Create an app**.
2. Google AppSheet will automatically scaffold a mobile application using your spreadsheet sheets.

### Step 2: Configure Tables
1. In the AppSheet Editor, go to **Data -> Tables** and verify that all three worksheets (`Rooms`, `Users`, `Bookings`) are imported.
2. If they are not, click **Add Table** to add them.

### Step 3: Configure Table Permissions
*   **Users**: Read-Only (to let staff view customers).
*   **Rooms**: Read, Update, Create, Delete (to manage hotel inventory).
*   **Bookings**: Read, Update (to change booking status from Pending to Approved/Rejected).

### Step 4: Configure Columns
1. In **Data -> Columns**, click on **Bookings**:
    *   Set `Status` as an Enum with values `Pending`, `Approved`, `Rejected`.
    *   Set `Receipt URL` type to **Url** or **Image** to view payment proofs.
2. Click on **Rooms**:
    *   Set `Status` as an Enum with values `Available`, `Booked`, `Cleaning`.
    *   Set `Image URL` type to **Image** to display room photographs.
    *   Set `Price` type to **Price**.

### Step 5: Design Views (UX)
1. Go to **UX -> Views** to create app screens:
    *   **Rooms Dashboard**: A deck or gallery view of the `Rooms` table grouped by `Status`.
    *   **Bookings List**: A deck view of the `Bookings` table grouped by `Status`, sorted by `Created At` descending.
    *   **Users List**: A table view of the `Users` table.
2. Click **Save** in the top right.

### Step 6: Install on Mobile
1. Go to **Users** in AppSheet, enter staff email addresses, and send invites.
2. Install the AppSheet app on iOS or Android, log in, and staff can manage the hotel in real-time.
