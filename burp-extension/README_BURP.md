# BugScribe AI — Burp Suite Extension

## Installation
- Open Burp Suite (Community or Pro)
- Extender → Extensions → Add
- Extension Type: Python
- Select Jython and the file `BugScribeExtension.py`
- Click Next to load. You should see "BugScribe AI extension loaded."

## Usage
- Right-click any HTTP request in Proxy, Repeater, or Target
- Choose "Send to BugScribe AI Report Generator"
- Fill in the dialog and click "Generate Report"

## Auth Token
- Create a file at `~/.bugscribe_token` containing your JWT token (from the app)
- The extension will include it as Authorization: Bearer <token>
