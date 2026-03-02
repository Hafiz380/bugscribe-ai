from burp import IBurpExtender, IContextMenuFactory
from java.util import ArrayList
from javax.swing import JMenuItem, JOptionPane, JPanel, JLabel, JTextField, JComboBox, JButton, BoxLayout
from java.awt import BorderLayout
import threading
import os
import sys
try:
    import urllib2
except:
    import urllib.request as urllib2
import json


class BugScribeContextMenu(IContextMenuFactory):
    def __init__(self, callbacks):
        self.callbacks = callbacks
        self.helpers = callbacks.getHelpers()

    def createMenuItems(self, invocation):
        items = ArrayList()
        menu_item = JMenuItem("Send to BugScribe AI Report Generator", actionPerformed=lambda x: self.handle(invocation))
        items.add(menu_item)
        return items

    def handle(self, invocation):
        try:
            messages = invocation.getSelectedMessages()
            if not messages or len(messages) == 0:
                JOptionPane.showMessageDialog(None, "No message selected.")
                return
            req_resp = messages[0]
            request_info = self.helpers.analyzeRequest(req_resp)
            headers = request_info.getHeaders()
            body = req_resp.getRequest()[request_info.getBodyOffset():]
            body_text = self.helpers.bytesToString(body)
            request_line = headers[0] if headers else ""
            host = request_info.getUrl().getHost()
            request_text = request_line + "\r\n" + "\r\n".join(headers[1:]) + "\r\n\r\n" + body_text

            panel = JPanel()
            panel.setLayout(BoxLayout(panel, BoxLayout.Y_AXIS))
            panel.add(JLabel("Target Domain"))
            domain_field = JTextField(host)
            panel.add(domain_field)
            panel.add(JLabel("Vulnerability Description (optional)"))
            desc_field = JTextField("")
            panel.add(desc_field)
            panel.add(JLabel("Platform"))
            platform_box = JComboBox(["hackerone", "bugcrowd", "generic"])
            panel.add(platform_box)
            generate_button = JButton("Generate Report")
            panel.add(generate_button)

            def do_generate(event):
                try:
                    token_path = os.path.expanduser("~/.bugscribe_token")
                    token = ""
                    if os.path.exists(token_path):
                        with open(token_path, "r") as f:
                            token = f.read().strip()
                    url = "http://localhost:8000/api/reports/generate"
                    payload = {
                        "raw_input": request_text,
                        "target_domain": domain_field.getText().strip(),
                        "platform": platform_box.getSelectedItem(),
                        "user_notes": desc_field.getText().strip(),
                    }
                    data = json.dumps(payload).encode("utf-8")
                    req = urllib2.Request(url, data=data, headers={"Content-Type": "application/json"})
                    if token:
                        req.add_header("Authorization", "Bearer " + token)
                    resp = urllib2.urlopen(req, timeout=30)
                    out = json.loads(resp.read().decode("utf-8"))
                    JOptionPane.showMessageDialog(None, "Report generated: ID %s" % out.get("id"))
                    try:
                        import webbrowser
                        webbrowser.open("http://localhost:5173/reports/%s" % out.get("id"))
                    except Exception:
                        pass
                except Exception as e:
                    JOptionPane.showMessageDialog(None, "Error: %s" % e)

            generate_button.addActionListener(do_generate)
            JOptionPane.showMessageDialog(None, panel, "BugScribe AI", JOptionPane.PLAIN_MESSAGE)
        except Exception as e:
            JOptionPane.showMessageDialog(None, "Error: %s" % e)


class BurpExtender(IBurpExtender):
    def registerExtenderCallbacks(self, callbacks):
        try:
            callbacks.setExtensionName("BugScribe AI")
            callbacks.registerContextMenuFactory(BugScribeContextMenu(callbacks))
            print("BugScribe AI extension loaded.")
        except Exception as e:
            print("Error loading extension: %s" % e)
