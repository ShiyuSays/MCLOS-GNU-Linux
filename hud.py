"""Non-focusable game overlay. Read hotkeys even when LWJGL grabs input."""
import ctypes as c,gi
gi.require_version('Gtk','3.0')
from gi.repository import Gtk,GLib
from game import Monitor,toggle,FPS,HIDE,sp
x=c.CDLL('libX11.so.6')
x.XOpenDisplay.restype=c.c_void_p
d=c.c_void_p(x.XOpenDisplay(None))
keys={x.XKeysymToKeycode(d,k):k for k in [0xffc7,0xffc9]}
previous=set()
meter=Monitor()
win=Gtk.Window(type=Gtk.WindowType.POPUP)
win.set_accept_focus(False)
win.set_keep_above(True)
win.set_default_size(480,21)
win.connect('realize',lambda w:w.get_window().set_pass_through(True))
text=Gtk.Label()
win.add(text)
css=Gtk.CssProvider()
css.load_from_data(b'* { background:#10232d; color:#82f8cb; font: bold 17px monospace; }')
win.get_style_context().add_provider(css,800)
text.get_style_context().add_provider(css,800)
def update():
    if HIDE.exists() or not FPS.exists():win.hide()
    else:
        text.set_text(meter.read())
        win.move(0,0);win.show_all();win.get_window().raise_()
    return True
def poll():
    global previous
    buf=(c.c_ubyte*32)()
    x.XQueryKeymap(d,buf)
    down={v for k,v in keys.items() if buf[k//8]&(1<<(k%8))}
    for key in down-previous:
        if key==0xffc9:toggle();update()
        elif FPS.exists():sp.Popen(['xdotool','key','--delay','100','Escape'])
    previous=down
    return True
GLib.timeout_add(40,poll)
GLib.timeout_add(1000,update)
Gtk.main()
