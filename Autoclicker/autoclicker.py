import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
from pynput import mouse, keyboard
from pynput.mouse import Button, Listener as MouseListener
from pynput.keyboard import Key, Listener as KeyboardListener
import sys

class AutoClicker:
    def __init__(self, root):
        self.root = root
        self.root.title("High-Performance AutoClicker")
        self.root.geometry("580x650")
        self.root.resizable(False, False)
        
        # Modern color scheme
        self.colors = {
            'bg': '#1e1e2e',  # Dark background
            'fg': '#cdd6f4',  # Light text
            'accent': '#89b4fa',  # Blue accent
            'accent_hover': '#74c7ec',
            'success': '#a6e3a1',  # Green
            'danger': '#f38ba8',  # Red
            'warning': '#f9e2af',  # Yellow
            'card_bg': '#313244',  # Card background
            'entry_bg': '#45475a',  # Entry background
            'button_bg': '#585b70',
            'button_hover': '#6c7086',
        }
        
        # Configure root background
        self.root.configure(bg=self.colors['bg'])
        
        # State variables
        self.is_clicking = False
        self.click_thread = None
        self.stop_event = threading.Event()
        self.clicks_per_second = 1000  # Default: 1000 clicks per second
        self.hotkey = None
        self.hotkey_string = "Not set"
        self.mouse_controller = mouse.Controller()
        self.keyboard_listener = None
        self.mouse_listener = None
        
        # GUI Setup
        self.setup_gui()
        
        # Start listeners
        self.start_listeners()
        
    def create_modern_button(self, parent, text, command, bg_color, hover_color, width=18, height=2):
        """Create a modern button with hover effects"""
        btn = tk.Button(parent, text=text, command=command, 
                       bg=bg_color, fg='white', 
                       font=("Segoe UI", 10, "bold"),
                       width=width, height=height,
                       relief='flat', borderwidth=0,
                       cursor='hand2',
                       activebackground=hover_color,
                       activeforeground='white')
        
        def on_enter(e):
            btn['background'] = hover_color
        def on_leave(e):
            btn['background'] = bg_color
            
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        return btn
    
    def setup_gui(self):
        # Header with title and subtitle
        header_frame = tk.Frame(self.root, bg=self.colors['bg'])
        header_frame.pack(fill="x", pady=(25, 20))
        
        title_label = tk.Label(header_frame, text="⚡ AutoClicker", 
                              font=("Segoe UI", 24, "bold"),
                              bg=self.colors['bg'], fg=self.colors['accent'])
        title_label.pack()
        
        subtitle_label = tk.Label(header_frame, text="High-Performance Click Automation", 
                                 font=("Segoe UI", 10),
                                 bg=self.colors['bg'], fg=self.colors['fg'])
        subtitle_label.pack(pady=(5, 0))
        
        # Hotkey selection card
        hotkey_card = tk.Frame(self.root, bg=self.colors['card_bg'], relief='flat')
        hotkey_card.pack(fill="x", padx=25, pady=12)
        
        hotkey_header = tk.Label(hotkey_card, text="🎹 Hotkey Configuration", 
                                font=("Segoe UI", 11, "bold"),
                                bg=self.colors['card_bg'], fg=self.colors['accent'],
                                anchor="w")
        hotkey_header.pack(fill="x", padx=15, pady=(15, 10))
        
        hotkey_content = tk.Frame(hotkey_card, bg=self.colors['card_bg'])
        hotkey_content.pack(fill="x", padx=15, pady=(0, 15))
        
        self.hotkey_label = tk.Label(hotkey_content, 
                                     text=f"Current: {self.hotkey_string}", 
                                     font=("Segoe UI", 10),
                                     bg=self.colors['card_bg'], fg=self.colors['fg'])
        self.hotkey_label.pack(anchor="w", pady=(0, 10))
        
        hotkey_btn = self.create_modern_button(hotkey_content, 
                                               "🔧 Set Hotkey", 
                                               self.set_hotkey, 
                                               self.colors['accent'],
                                               self.colors['accent_hover'],
                                               width=20, height=1)
        hotkey_btn.pack(fill="x")
        
        # Click rate card
        rate_card = tk.Frame(self.root, bg=self.colors['card_bg'], relief='flat')
        rate_card.pack(fill="x", padx=25, pady=12)
        
        rate_header = tk.Label(rate_card, text="⚙️ Click Rate", 
                              font=("Segoe UI", 11, "bold"),
                              bg=self.colors['card_bg'], fg=self.colors['accent'],
                              anchor="w")
        rate_header.pack(fill="x", padx=15, pady=(15, 10))
        
        rate_content = tk.Frame(rate_card, bg=self.colors['card_bg'])
        rate_content.pack(fill="x", padx=15, pady=(0, 15))
        
        rate_label = tk.Label(rate_content, text="Clicks Per Second", 
                             font=("Segoe UI", 9),
                             bg=self.colors['card_bg'], fg=self.colors['fg'],
                             anchor="w")
        rate_label.pack(fill="x", pady=(0, 5))
        
        self.rate_var = tk.StringVar(value="1000")
        rate_entry = tk.Entry(rate_content, textvariable=self.rate_var, 
                             font=("Segoe UI", 11),
                             bg=self.colors['entry_bg'], fg=self.colors['fg'],
                             insertbackground=self.colors['accent'],
                             relief='flat', borderwidth=0)
        rate_entry.pack(fill="x", ipady=8, pady=(0, 8))
        
        rate_info = tk.Label(rate_content, 
                            text="💡 Recommended: 100-5000 CPS\n   Very high rates (>5000) may not be achievable",
                            font=("Segoe UI", 8),
                            bg=self.colors['card_bg'], fg='#6c7086',
                            justify="left", anchor="w")
        rate_info.pack(fill="x")
        
        # Status card
        status_card = tk.Frame(self.root, bg=self.colors['card_bg'], relief='flat')
        status_card.pack(fill="x", padx=25, pady=12)
        
        status_header = tk.Label(status_card, text="📊 Status", 
                                font=("Segoe UI", 11, "bold"),
                                bg=self.colors['card_bg'], fg=self.colors['accent'],
                                anchor="w")
        status_header.pack(fill="x", padx=15, pady=(15, 10))
        
        status_content = tk.Frame(status_card, bg=self.colors['card_bg'])
        status_content.pack(fill="x", padx=15, pady=(0, 15))
        
        status_indicator_frame = tk.Frame(status_content, bg=self.colors['card_bg'])
        status_indicator_frame.pack(fill="x", pady=(0, 10))
        
        self.status_indicator = tk.Label(status_indicator_frame, text="●", 
                                        font=("Segoe UI", 16),
                                        bg=self.colors['card_bg'], fg=self.colors['danger'])
        self.status_indicator.pack(side="left", padx=(0, 8))
        
        self.status_label = tk.Label(status_indicator_frame, text="Inactive", 
                                    font=("Segoe UI", 11, "bold"),
                                    bg=self.colors['card_bg'], fg=self.colors['fg'])
        self.status_label.pack(side="left")
        
        self.clicks_count_label = tk.Label(status_content, text="Total Clicks: 0", 
                                          font=("Segoe UI", 10),
                                          bg=self.colors['card_bg'], fg=self.colors['fg'])
        self.clicks_count_label.pack(anchor="w")
        
        self.clicks_count = 0
        
        # Control buttons
        control_frame = tk.Frame(self.root, bg=self.colors['bg'])
        control_frame.pack(pady=25)
        
        self.start_btn = self.create_modern_button(control_frame, 
                                                   "▶ Start", 
                                                   self.toggle_clicking, 
                                                   self.colors['success'],
                                                   '#94e2d5',
                                                   width=18, height=2)
        self.start_btn.pack(side="left", padx=8)
        
        exit_btn = self.create_modern_button(control_frame, 
                                             "✕ Exit", 
                                             self.on_closing, 
                                             self.colors['danger'],
                                             '#eba0ac',
                                             width=18, height=2)
        exit_btn.pack(side="left", padx=8)
        
        # Footer instructions
        instructions = tk.Label(self.root, 
                               text="Press your configured hotkey to toggle clicking",
                               font=("Segoe UI", 8),
                               bg=self.colors['bg'], fg='#6c7086')
        instructions.pack(pady=(0, 20))
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def set_hotkey(self):
        """Open a dialog to set the hotkey"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Set Hotkey")
        dialog.geometry("450x200")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg=self.colors['bg'])
        
        # Modern dialog styling
        header = tk.Label(dialog, text="🎹 Set Your Hotkey", 
                         font=("Segoe UI", 14, "bold"),
                         bg=self.colors['bg'], fg=self.colors['accent'])
        header.pack(pady=(25, 10))
        
        label = tk.Label(dialog, 
                        text="Press any key or mouse button\n(including side buttons)", 
                        font=("Segoe UI", 10),
                        bg=self.colors['bg'], fg=self.colors['fg'],
                        justify="center")
        label.pack(pady=10)
        
        indicator = tk.Label(dialog, text="⏳ Waiting...", 
                            font=("Segoe UI", 9),
                            bg=self.colors['bg'], fg='#6c7086')
        indicator.pack(pady=5)
        
        self.waiting_for_hotkey = True
        self.new_hotkey = None
        self.new_hotkey_string = None
        
        def on_key_press(key):
            if self.waiting_for_hotkey:
                try:
                    self.new_hotkey = key
                    self.new_hotkey_string = key.char if hasattr(key, 'char') and key.char else str(key)
                except:
                    self.new_hotkey_string = str(key)
                self.waiting_for_hotkey = False
                indicator.config(text="✓ Key detected!", fg=self.colors['success'])
                dialog.after(300, dialog.destroy)
        
        def on_mouse_click(x, y, button, pressed):
            if pressed and self.waiting_for_hotkey:
                self.new_hotkey = button
                self.new_hotkey_string = str(button).replace("Button.", "")
                self.waiting_for_hotkey = False
                indicator.config(text="✓ Button detected!", fg=self.colors['success'])
                dialog.after(300, dialog.destroy)
        
        key_listener = KeyboardListener(on_press=on_key_press)
        mouse_listener = MouseListener(on_click=on_mouse_click)
        
        key_listener.start()
        mouse_listener.start()
        
        def cleanup():
            key_listener.stop()
            mouse_listener.stop()
        
        dialog.protocol("WM_DELETE_WINDOW", lambda: [cleanup(), dialog.destroy()])
        
        dialog.wait_window()
        cleanup()
        
        if self.new_hotkey is not None:
            self.hotkey = self.new_hotkey
            self.hotkey_string = self.new_hotkey_string
            self.hotkey_label.config(text=f"Current: {self.hotkey_string}")
            self.restart_listeners()
            # Modern success message
            success_msg = tk.Toplevel(self.root)
            success_msg.title("Success")
            success_msg.geometry("350x120")
            success_msg.configure(bg=self.colors['bg'])
            success_msg.transient(self.root)
            tk.Label(success_msg, text="✓ Hotkey Set!", 
                    font=("Segoe UI", 12, "bold"),
                    bg=self.colors['bg'], fg=self.colors['success']).pack(pady=20)
            tk.Label(success_msg, text=f"Hotkey: {self.hotkey_string}", 
                    font=("Segoe UI", 10),
                    bg=self.colors['bg'], fg=self.colors['fg']).pack()
            success_msg.after(2000, success_msg.destroy)
    
    def start_listeners(self):
        """Start keyboard and mouse listeners"""
        self.keyboard_listener = KeyboardListener(on_press=self.on_key_press)
        self.mouse_listener = MouseListener(on_click=self.on_mouse_click)
        self.keyboard_listener.start()
        self.mouse_listener.start()
    
    def restart_listeners(self):
        """Restart listeners after hotkey change"""
        if self.keyboard_listener:
            self.keyboard_listener.stop()
        if self.mouse_listener:
            self.mouse_listener.stop()
        self.start_listeners()
    
    def on_key_press(self, key):
        """Handle keyboard key press"""
        if self.hotkey is not None:
            try:
                if key == self.hotkey or (hasattr(key, 'char') and hasattr(self.hotkey, 'char') 
                                         and key.char == self.hotkey.char):
                    self.toggle_clicking()
            except:
                if str(key) == str(self.hotkey):
                    self.toggle_clicking()
    
    def on_mouse_click(self, x, y, button, pressed):
        """Handle mouse button press"""
        if pressed and self.hotkey is not None and button == self.hotkey:
            self.toggle_clicking()
    
    def toggle_clicking(self):
        """Toggle clicking on/off"""
        if not self.is_clicking:
            self.start_clicking()
        else:
            self.stop_clicking()
    
    def start_clicking(self):
        """Start the clicking thread"""
        if self.hotkey is None:
            # Modern warning dialog
            warning = tk.Toplevel(self.root)
            warning.title("Warning")
            warning.geometry("350x120")
            warning.configure(bg=self.colors['bg'])
            warning.transient(self.root)
            tk.Label(warning, text="⚠️ Warning", 
                    font=("Segoe UI", 12, "bold"),
                    bg=self.colors['bg'], fg=self.colors['warning']).pack(pady=20)
            tk.Label(warning, text="Please set a hotkey first!", 
                    font=("Segoe UI", 10),
                    bg=self.colors['bg'], fg=self.colors['fg']).pack()
            warning.after(2000, warning.destroy)
            return
        
        try:
            self.clicks_per_second = float(self.rate_var.get())
            if self.clicks_per_second <= 0:
                raise ValueError("Rate must be positive")
        except ValueError:
            # Modern error dialog
            error = tk.Toplevel(self.root)
            error.title("Error")
            error.geometry("350x120")
            error.configure(bg=self.colors['bg'])
            error.transient(self.root)
            tk.Label(error, text="✕ Error", 
                    font=("Segoe UI", 12, "bold"),
                    bg=self.colors['bg'], fg=self.colors['danger']).pack(pady=20)
            tk.Label(error, text="Please enter a valid number!", 
                    font=("Segoe UI", 10),
                    bg=self.colors['bg'], fg=self.colors['fg']).pack()
            error.after(2000, error.destroy)
            return
        
        self.is_clicking = True
        self.stop_event.clear()
        self.clicks_count = 0
        
        # Create thread with daemon flag to reduce system impact
        self.click_thread = threading.Thread(target=self.click_loop, daemon=True)
        self.click_thread.start()
        
        self.status_label.config(text="Active", fg=self.colors['success'])
        self.status_indicator.config(fg=self.colors['success'])
        self.start_btn.config(text="⏸ Stop", bg=self.colors['danger'], 
                             activebackground='#eba0ac')
    
    def stop_clicking(self):
        """Stop the clicking thread"""
        self.is_clicking = False
        self.stop_event.set()
        
        if self.click_thread and self.click_thread.is_alive():
            self.click_thread.join(timeout=0.1)
        
        self.status_label.config(text="Inactive", fg=self.colors['fg'])
        self.status_indicator.config(fg=self.colors['danger'])
        self.start_btn.config(text="▶ Start", bg=self.colors['success'],
                             activebackground='#94e2d5')
    
    def click_loop(self):
        """High-performance clicking loop optimized for maximum speed and minimal lag"""
        # Try to set lower thread priority to reduce system lag (Windows only)
        try:
            if sys.platform == 'win32':
                import ctypes
                # Set thread to below normal priority to reduce system lag
                THREAD_PRIORITY_BELOW_NORMAL = 0x00010000
                thread_id = ctypes.windll.kernel32.GetCurrentThreadId()
                thread_handle = ctypes.windll.kernel32.OpenThread(0x1F03FF, False, thread_id)
                if thread_handle:
                    ctypes.windll.kernel32.SetThreadPriority(thread_handle, 
                                                            THREAD_PRIORITY_BELOW_NORMAL)
                    ctypes.windll.kernel32.CloseHandle(thread_handle)
        except:
            pass  # Ignore if priority setting fails (not critical)
        
        delay = 1.0 / self.clicks_per_second if self.clicks_per_second > 0 else 0.001
        
        # For extremely high rates, use batch clicking
        if self.clicks_per_second > 5000:
            # Batch mode: click multiple times per iteration
            batch_size = max(1, int(self.clicks_per_second / 1000))
            delay = 1.0 / (self.clicks_per_second / batch_size)
        else:
            batch_size = 1
        
        # For very high rates, use minimal delay
        if delay < 0.00001:  # Less than 0.01ms delay
            delay = 0.00001
        
        # GUI update throttling - update less frequently to reduce lag
        gui_update_interval = max(500, int(self.clicks_per_second / 2))  # Update every 500 clicks or half-second worth
        last_gui_update = 0
        
        # Use time.perf_counter for high precision timing
        while not self.stop_event.is_set():
            start_time = time.perf_counter()
            
            # Perform clicks (batch if needed)
            for _ in range(batch_size):
                if self.stop_event.is_set():
                    break
                self.mouse_controller.click(Button.left)
                self.clicks_count += 1
            
            # Update GUI less frequently to reduce lag (only update every N clicks)
            if self.clicks_count - last_gui_update >= gui_update_interval:
                count = self.clicks_count  # Capture value to avoid closure issue
                # Use after_idle for better performance - only updates when GUI is idle
                try:
                    self.root.after_idle(lambda c=count: self.clicks_count_label.config(
                        text=f"Total Clicks: {c:,}"))
                except:
                    pass  # Ignore if root is destroyed
                last_gui_update = self.clicks_count
            
            # Calculate sleep time to maintain rate
            elapsed = time.perf_counter() - start_time
            sleep_time = delay - elapsed
            
            if sleep_time > 0:
                # Use time.sleep for longer delays
                if sleep_time > 0.001:  # > 1ms
                    time.sleep(sleep_time)
                elif sleep_time > 0.0001:  # > 0.1ms but < 1ms
                    # For very short delays, use a small sleep to reduce CPU usage
                    time.sleep(sleep_time * 0.5)  # Sleep for half the time to allow other threads
                else:
                    # For microsecond delays, use a minimal yield instead of busy-wait
                    # This reduces CPU usage significantly
                    end_time = start_time + delay
                    # Use a small sleep to yield CPU time
                    while time.perf_counter() < end_time and not self.stop_event.is_set():
                        if time.perf_counter() < end_time - 0.00005:  # If more than 0.05ms remaining
                            time.sleep(0.00001)  # Tiny sleep to yield CPU
                        # Otherwise continue (very short remaining time)
            # If we're behind schedule, add a tiny yield to prevent CPU hogging
            elif elapsed > delay * 2:  # If we're significantly behind
                time.sleep(0.0001)  # Small yield to allow other processes
    
    def on_closing(self):
        """Clean up on exit"""
        self.stop_clicking()
        if self.keyboard_listener:
            self.keyboard_listener.stop()
        if self.mouse_listener:
            self.mouse_listener.stop()
        self.root.destroy()
        sys.exit(0)

def main():
    root = tk.Tk()
    app = AutoClicker(root)
    root.mainloop()

if __name__ == "__main__":
    main()

