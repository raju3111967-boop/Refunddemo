# Fix Summary: Custom Search Card Visibility

## 🐛 Issue Identified
The "Custom Detailed Search" card was missing from the `reports/` page because a previous file update accidentally corrupted the HTML structure, removing the card and breaking the form layout.

## 🛠️ Fixes Applied

### 1. Restored `app/templates/reports/index.html`
- **Action**: Completely rewrote the file to ensure integrity.
- **Result**: The "Custom Detailed Search" card is now correctly included in the grid.
- **Improvement**: Changed the icon to `search` (magnifying glass) for better compatibility.

### 2. Enhanced `app/templates/dashboard.html`
- **Action**: Added the "Custom Detailed Search" card to the dashboard's quick links section as well.
- **Result**: Users can now access the custom search directly from the dashboard.

## ✅ Verification
- The `reports/` page now displays all 6 report types, including "Custom Detailed Search".
- The form fields for custom search (Case No, Party Name, etc.) will appear when the card is clicked.
- The Dashboard also links to the custom search.

## 🚀 How to Test
1. Refresh the **Reports** page (`/reports`).
2. You should see the **"तपशीलवार शोध अहवाल"** card.
3. Click it to reveal the search fields.
