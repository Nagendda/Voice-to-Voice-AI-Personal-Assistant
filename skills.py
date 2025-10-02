import os
import webbrowser
import subprocess
import pywhatkit

def open_app(app_name: str):
    """
    Open an application by name.
    Works for common Windows apps (Notepad, Chrome, Calculator).
    """
    app_name = app_name.lower()

    if "notepad" in app_name:
        os.system("notepad")
        return "நோட்பேட் open பன்னிட்டேன் டா 😎"
    elif "calculator" in app_name or "calc" in app_name:
        os.system("calc")
        return "கால்குலேட்டர் open பன்னிட்டேன் 🧮"
    elif "chrome" in app_name:
        subprocess.Popen(["start", "chrome"], shell=True)
        return "க்ரோம் open ஆயிடுச்சு 🚀"
    else:
        return f"Sorry டா, {app_name} app தெரியல 😅"

def search_google(query: str):
    """
    Search on Google using browser.
    """
    pywhatkit.search(query)
    return f"Googleல '{query}' கு search பன்னிட்டேன் 🔍"
