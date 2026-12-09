import os
import socket
import threading
from kivy.app import App
from kivy.uix.label import Label
from kivy.clock import Clock
from kivy.utils import platform
from kivy.core.window import Window
from server_main import FastHTTPServer, HadithRequestHandler

def start_local_server():
    server = FastHTTPServer(("127.0.0.1", 8766), HadithRequestHandler)
    server.serve_forever()

def is_server_ready(port=8766):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.5):
            return True
    except Exception:
        return False

class HadithAndroidApp(App):
    webview = None

    def build(self):
        threading.Thread(target=start_local_server, daemon=True).start()
        Window.bind(on_keyboard=self.on_key_down)
        if platform == 'android':
            Clock.schedule_interval(self.check_and_open, 0.5)
        return Label(text="جاري تهيئة الموسوعة...", font_size='20sp')

    def on_key_down(self, window, key, *args):
        if key == 27 and self.webview is not None:
            from android.runnable import run_on_ui_thread
            @run_on_ui_thread
            def go_back():
                if self.webview.canGoBack():
                    self.webview.goBack()
                else:
                    self.webview.loadUrl("http://127.0.0")
            go_back()
            return True
        return False

    def check_and_open(self, dt):
        if not is_server_ready(8766):
            return True
        Clock.unschedule(self.check_and_open)
        from jnius import autoclass
        from android.runnable import run_on_ui_thread

        WebView = autoclass('android.webkit.WebView')
        WebViewClient = autoclass('android.webkit.WebViewClient')
        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        activity = PythonActivity.mActivity

        @run_on_ui_thread
        def create_view():
            wv = WebView(activity)
            settings = wv.getSettings()
            settings.setJavaScriptEnabled(True)
            settings.setDomStorageEnabled(True)
            settings.setAllowFileAccess(True)
            wv.setWebViewClient(WebViewClient())
            
            boot_html = '<!DOCTYPE html><html><body style="background:#f4fdfb;"><script>window.location.replace("http://127.0.0.1:8766/");</script></body></html>'
            wv.loadDataWithBaseURL("http://127.0.0.1:8766/", boot_html, "text/html", "UTF-8", None)
            self.webview = wv
            activity.setContentView(wv)

        create_view()
        return False

if __name__ == '__main__':
    HadithAndroidApp().run()
