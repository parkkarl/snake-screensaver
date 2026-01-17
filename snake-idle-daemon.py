#!/usr/bin/env python3
"""
Idle monitor daemon that launches snake screensaver after inactivity
Uses GNOME's Mutter IdleMonitor via D-Bus
"""

import subprocess
import os
import gi
gi.require_version('Gio', '2.0')
from gi.repository import Gio, GLib

IDLE_TIMEOUT_MS = 120000  # 2 minutes in milliseconds
SCREENSAVER_CMD = [os.path.expanduser("~/.local/bin/snake-screensaver")]

class IdleMonitor:
    def __init__(self):
        self.screensaver_process = None
        self.watch_id = None

        # Connect to Mutter's IdleMonitor
        self.bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
        self.proxy = Gio.DBusProxy.new_sync(
            self.bus,
            Gio.DBusProxyFlags.NONE,
            None,
            "org.gnome.Mutter.IdleMonitor",
            "/org/gnome/Mutter/IdleMonitor/Core",
            "org.gnome.Mutter.IdleMonitor",
            None
        )

        self.setup_idle_watch()

    def setup_idle_watch(self):
        """Set up a watch for when user becomes idle"""
        try:
            result = self.proxy.call_sync(
                "AddIdleWatch",
                GLib.Variant("(t)", (IDLE_TIMEOUT_MS,)),
                Gio.DBusCallFlags.NONE,
                -1,
                None
            )
            self.watch_id = result.unpack()[0]
            print(f"Idle watch set up with ID {self.watch_id} for {IDLE_TIMEOUT_MS}ms")
        except Exception as e:
            print(f"Failed to set up idle watch: {e}")
            return

        # Connect to the WatchFired signal
        self.bus.signal_subscribe(
            "org.gnome.Mutter.IdleMonitor",
            "org.gnome.Mutter.IdleMonitor",
            "WatchFired",
            "/org/gnome/Mutter/IdleMonitor/Core",
            None,
            Gio.DBusSignalFlags.NONE,
            self.on_watch_fired,
            None
        )

    def on_watch_fired(self, connection, sender, path, interface, signal, params, user_data):
        """Called when idle timeout is reached"""
        watch_id = params.unpack()[0]

        if watch_id == self.watch_id:
            print("User is idle, launching screensaver...")
            self.launch_screensaver()

    def launch_screensaver(self):
        """Launch the snake screensaver"""
        if self.screensaver_process and self.screensaver_process.poll() is None:
            return  # Already running

        try:
            self.screensaver_process = subprocess.Popen(
                SCREENSAVER_CMD,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            print("Screensaver launched")
        except Exception as e:
            print(f"Failed to launch screensaver: {e}")

    def run(self):
        """Run the main loop"""
        print("Snake idle daemon started")
        print(f"Screensaver will activate after {IDLE_TIMEOUT_MS // 1000} seconds of inactivity")
        loop = GLib.MainLoop()
        try:
            loop.run()
        except KeyboardInterrupt:
            print("\nDaemon stopped")


if __name__ == "__main__":
    monitor = IdleMonitor()
    monitor.run()
