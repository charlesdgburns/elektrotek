import sys
import frida

# A broad script that monitors object allocations or standard JS actions
js_code = """
console.log("[+] Frida successfully injected into PID: " + Process.id);

// Intercept all calls to console.log inside the app's JS engine
var nativeLog = console.log;
console.log = function() {
    var args = Array.prototype.slice.call(arguments);
    // Print app's internal console logs back to your Python terminal
    send("[App Log]: " + args.join(" "));
    nativeLog.apply(console, arguments);
};

// Hook general object creation or function execution if possible
try {
    Java.perform(function() {
        // (Just a safety check in case it detects a Java runtime, though VictronConnect is native/Qt)
    });
} catch(err) {}
"""


def on_message(message, data):
  if message["type"] == "send":
    print(f"{message['payload']}")
  else:
    print(message)


session = frida.attach("VictronConnect.exe")
script = session.create_script(js_code)
script.on("message", on_message)
script.load()

print(
    "[*] Sanity check running. Interact with the app (click tabs, open"
    " settings)..."
)
sys.stdin.read()