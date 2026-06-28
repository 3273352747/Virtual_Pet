import math
import random
import time
import tkinter as tk
from tkinter import messagebox


TRANSPARENT = "#ff00ff"
PET_W = 190
PET_H = 178
GROUND_Y = 126


class DesktopPet:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("虚拟桌宠")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.configure(bg=TRANSPARENT)

        try:
            self.root.wm_attributes("-transparentcolor", TRANSPARENT)
        except tk.TclError:
            pass

        self.canvas = tk.Canvas(
            self.root,
            width=PET_W,
            height=PET_H,
            bg=TRANSPARENT,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack(fill="both", expand=True)

        self.screen_w = self.root.winfo_screenwidth()
        self.screen_h = self.root.winfo_screenheight()
        self.x = self.screen_w - PET_W - 70
        self.y = self.screen_h - PET_H - 90
        self.root.geometry(f"{PET_W}x{PET_H}+{self.x}+{self.y}")

        self.state = "idle"
        self.message = "你好！"
        self.message_until = time.time() + 2.5
        self.direction = -1
        self.dragging = False
        self.drag_offset_x = 0
        self.drag_offset_y = 0
        self.frame = 0
        self.next_decision_at = time.time() + 1.0
        self.last_tick = time.time()
        self.follow_mouse = False

        self.hunger = 78
        self.energy = 82
        self.fun = 70

        self.canvas.bind("<ButtonPress-1>", self.start_drag)
        self.canvas.bind("<B1-Motion>", self.drag)
        self.canvas.bind("<ButtonRelease-1>", self.stop_drag)
        self.canvas.bind("<Double-Button-1>", lambda _event: self.pet())
        self.canvas.bind("<Button-3>", self.show_menu)

        self.menu = tk.Menu(self.root, tearoff=0)
        self.menu.add_command(label="喂食", command=self.feed)
        self.menu.add_command(label="摸摸", command=self.pet)
        self.menu.add_command(label="睡觉", command=self.nap)
        self.menu.add_checkbutton(
            label="跟随鼠标",
            command=self.toggle_follow_mouse,
        )
        self.menu.add_separator()
        self.menu.add_command(label="关于", command=self.about)
        self.menu.add_command(label="退出", command=self.quit)

        self.root.protocol("WM_DELETE_WINDOW", self.quit)
        self.tick()

    def start_drag(self, event):
        self.dragging = True
        self.state = "held"
        self.drag_offset_x = event.x
        self.drag_offset_y = event.y
        self.say("飞起来啦！")

    def drag(self, event):
        new_x = self.root.winfo_pointerx() - self.drag_offset_x
        new_y = self.root.winfo_pointery() - self.drag_offset_y
        self.move_to(new_x, new_y)

    def stop_drag(self, _event):
        self.dragging = False
        self.state = "idle"
        self.next_decision_at = time.time() + 0.5

    def show_menu(self, event):
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    def toggle_follow_mouse(self):
        self.follow_mouse = not self.follow_mouse
        self.say("跟着你！" if self.follow_mouse else "自由活动！")

    def feed(self):
        self.hunger = min(100, self.hunger + 28)
        self.energy = min(100, self.energy + 4)
        self.state = "happy"
        self.say("真好吃！")
        self.next_decision_at = time.time() + 2.0

    def pet(self):
        self.fun = min(100, self.fun + 24)
        self.energy = min(100, self.energy + 2)
        self.state = "happy"
        self.say("再摸摸！")
        self.next_decision_at = time.time() + 1.8

    def nap(self):
        self.state = "sleep"
        self.say("呼呼...")
        self.next_decision_at = time.time() + 6.0

    def about(self):
        messagebox.showinfo(
            "虚拟桌宠",
            "一个小小的桌面伙伴。\n\n"
            "左键拖拽：移动宠物\n"
            "双击宠物：摸摸\n"
            "右键宠物：打开功能菜单",
        )

    def quit(self):
        self.root.destroy()

    def say(self, text, seconds=2.2):
        self.message = text
        self.message_until = time.time() + seconds

    def move_to(self, x, y):
        max_x = self.screen_w - PET_W
        max_y = self.screen_h - PET_H
        self.x = max(0, min(max_x, int(x)))
        self.y = max(0, min(max_y, int(y)))
        self.root.geometry(f"{PET_W}x{PET_H}+{self.x}+{self.y}")

    def choose_state(self, now):
        if self.dragging:
            return

        if self.energy < 20 and self.state != "sleep":
            self.state = "sleep"
            self.say("困了...")
            self.next_decision_at = now + random.uniform(5.0, 8.0)
            return

        if self.hunger < 25 and now > self.message_until:
            self.say("想吃点？")

        if self.follow_mouse:
            self.state = "walk"
            self.next_decision_at = now + 0.4
            return

        if now < self.next_decision_at:
            return

        roll = random.random()
        if self.state == "sleep":
            self.energy = min(100, self.energy + 18)
            self.state = "idle"
            self.say("醒啦！")
            self.next_decision_at = now + random.uniform(2.0, 3.5)
        elif roll < 0.42:
            self.state = "walk"
            self.direction = random.choice([-1, 1])
            self.next_decision_at = now + random.uniform(1.2, 3.8)
        elif roll < 0.68:
            self.state = "idle"
            self.next_decision_at = now + random.uniform(1.5, 4.0)
        elif roll < 0.84:
            self.state = "happy"
            self.say(random.choice(["你好！", "点点我！", "今天真好！"]))
            self.next_decision_at = now + random.uniform(1.2, 2.0)
        else:
            self.state = "sleep"
            self.say("Zzz...")
            self.next_decision_at = now + random.uniform(4.0, 7.0)

    def update_needs(self, dt):
        if self.dragging:
            return

        self.hunger = max(0, self.hunger - dt * 0.9)
        self.fun = max(0, self.fun - dt * 0.65)

        if self.state == "sleep":
            self.energy = min(100, self.energy + dt * 4.2)
            self.hunger = max(0, self.hunger - dt * 0.35)
        elif self.state == "walk":
            self.energy = max(0, self.energy - dt * 1.4)
        else:
            self.energy = max(0, self.energy - dt * 0.28)

    def update_motion(self):
        if self.dragging:
            return

        if self.follow_mouse:
            target_x = self.root.winfo_pointerx() - PET_W // 2
            target_y = self.root.winfo_pointery() - PET_H // 2
            dx = target_x - self.x
            dy = target_y - self.y
            distance = max(1, math.hypot(dx, dy))
            speed = 8
            self.direction = 1 if dx >= 0 else -1
            if distance > 40:
                self.move_to(
                    self.x + dx / distance * speed,
                    self.y + dy / distance * speed,
                )
            return

        if self.state == "walk":
            step = self.direction * 3
            next_x = self.x + step
            if next_x <= 0 or next_x >= self.screen_w - PET_W:
                self.direction *= -1
                next_x = self.x + self.direction * 3
            self.move_to(next_x, self.y)

    def mood(self):
        average = (self.hunger + self.energy + self.fun) / 3
        if self.state == "sleep":
            return "sleep"
        if self.state == "happy" or average > 70:
            return "happy"
        if average < 30:
            return "sad"
        return "calm"

    def tick(self):
        now = time.time()
        dt = min(0.2, now - self.last_tick)
        self.last_tick = now
        self.frame += 1

        self.update_needs(dt)
        self.choose_state(now)
        self.update_motion()
        self.draw()

        self.root.after(33, self.tick)

    def draw(self):
        c = self.canvas
        c.delete("all")

        phase = self.frame / 8
        bob = math.sin(phase) * (4 if self.state in {"walk", "happy"} else 1.5)
        squash = 1.0 + (0.035 * math.sin(phase) if self.state == "happy" else 0)
        mood = self.mood()

        shadow_w = 100 + int(abs(bob) * 2)
        c.create_oval(
            PET_W // 2 - shadow_w // 2,
            GROUND_Y + 26,
            PET_W // 2 + shadow_w // 2,
            GROUND_Y + 39,
            fill="#5c6470",
            outline="",
            stipple="gray50",
        )

        body_cx = PET_W // 2
        body_cy = GROUND_Y + bob
        body_w = 88 * squash
        body_h = 82 / squash

        ear_shift = 5 if self.state == "happy" else 0
        c.create_polygon(
            body_cx - 42,
            body_cy - 34,
            body_cx - 24,
            body_cy - 78 - ear_shift,
            body_cx - 4,
            body_cy - 40,
            fill="#7cc7ff",
            outline="#2e6e9e",
            width=3,
        )
        c.create_polygon(
            body_cx + 42,
            body_cy - 34,
            body_cx + 24,
            body_cy - 78 - ear_shift,
            body_cx + 4,
            body_cy - 40,
            fill="#7cc7ff",
            outline="#2e6e9e",
            width=3,
        )
        c.create_polygon(
            body_cx - 29,
            body_cy - 40,
            body_cx - 24,
            body_cy - 63 - ear_shift,
            body_cx - 13,
            body_cy - 42,
            fill="#ffc1d6",
            outline="",
        )
        c.create_polygon(
            body_cx + 29,
            body_cy - 40,
            body_cx + 24,
            body_cy - 63 - ear_shift,
            body_cx + 13,
            body_cy - 42,
            fill="#ffc1d6",
            outline="",
        )

        c.create_oval(
            body_cx - body_w / 2,
            body_cy - body_h / 2,
            body_cx + body_w / 2,
            body_cy + body_h / 2,
            fill="#8fd7ff",
            outline="#2e6e9e",
            width=3,
        )

        c.create_oval(
            body_cx - 31,
            body_cy + 8,
            body_cx + 31,
            body_cy + 42,
            fill="#f4fbff",
            outline="",
        )

        tail_angle = math.sin(phase * 1.6) * 8
        tail_x = body_cx - 47 if self.direction > 0 else body_cx + 47
        tail_end_x = tail_x - self.direction * (34 + tail_angle)
        c.create_line(
            tail_x,
            body_cy + 5,
            tail_end_x,
            body_cy - 4,
            tail_end_x - self.direction * 11,
            body_cy - 18,
            fill="#2e6e9e",
            width=7,
            capstyle=tk.ROUND,
            smooth=True,
        )
        c.create_line(
            tail_x,
            body_cy + 5,
            tail_end_x,
            body_cy - 4,
            tail_end_x - self.direction * 11,
            body_cy - 18,
            fill="#8fd7ff",
            width=4,
            capstyle=tk.ROUND,
            smooth=True,
        )

        self.draw_face(c, body_cx, body_cy, mood, phase)
        self.draw_feet(c, body_cx, body_cy, phase)
        self.draw_status(c)
        self.draw_bubble(c)

    def draw_face(self, c, x, y, mood, phase):
        eye_y = y - 14
        blink = self.frame % 140 in range(0, 5)

        if mood == "sleep":
            c.create_arc(x - 29, eye_y - 5, x - 11, eye_y + 9, start=200, extent=140, style=tk.ARC, width=3)
            c.create_arc(x + 11, eye_y - 5, x + 29, eye_y + 9, start=200, extent=140, style=tk.ARC, width=3)
            c.create_text(x + 44, y - 42, text="Z", fill="#2e6e9e", font=("Segoe UI", 14, "bold"))
            c.create_text(x + 58, y - 58, text="z", fill="#2e6e9e", font=("Segoe UI", 10, "bold"))
        elif blink:
            c.create_line(x - 29, eye_y, x - 13, eye_y, fill="#1d425f", width=3)
            c.create_line(x + 13, eye_y, x + 29, eye_y, fill="#1d425f", width=3)
        else:
            eye_size = 8 if mood == "happy" else 6
            c.create_oval(x - 29, eye_y - eye_size, x - 13, eye_y + eye_size, fill="#1d425f", outline="")
            c.create_oval(x + 13, eye_y - eye_size, x + 29, eye_y + eye_size, fill="#1d425f", outline="")
            c.create_oval(x - 24, eye_y - 5, x - 20, eye_y - 1, fill="#ffffff", outline="")
            c.create_oval(x + 18, eye_y - 5, x + 22, eye_y - 1, fill="#ffffff", outline="")

        c.create_oval(x - 5, y + 1, x + 5, y + 8, fill="#2d5b79", outline="")

        if mood == "sad":
            c.create_arc(x - 13, y + 16, x + 13, y + 34, start=20, extent=140, style=tk.ARC, width=3)
        elif mood == "happy":
            c.create_arc(x - 18, y + 5, x + 18, y + 29, start=200, extent=140, style=tk.ARC, width=3)
            c.create_oval(x - 42, y + 3, x - 30, y + 13, fill="#ff9fc2", outline="")
            c.create_oval(x + 30, y + 3, x + 42, y + 13, fill="#ff9fc2", outline="")
        else:
            c.create_line(x, y + 8, x - 8, y + 16, fill="#2d5b79", width=2)
            c.create_line(x, y + 8, x + 8, y + 16, fill="#2d5b79", width=2)

        if self.state == "held":
            c.create_text(x, y - 50, text="!", fill="#ff6b5a", font=("Segoe UI", 18, "bold"))

    def draw_feet(self, c, x, y, phase):
        walk = self.state == "walk"
        left_lift = math.sin(phase) * 5 if walk else 0
        right_lift = -math.sin(phase) * 5 if walk else 0
        c.create_oval(x - 35, y + 36 + left_lift, x - 5, y + 52 + left_lift, fill="#5bb9ed", outline="#2e6e9e", width=2)
        c.create_oval(x + 5, y + 36 + right_lift, x + 35, y + 52 + right_lift, fill="#5bb9ed", outline="#2e6e9e", width=2)

    def draw_status(self, c):
        stats = [
            ("饱", self.hunger, "#ff9f43"),
            ("精", self.energy, "#54a0ff"),
            ("乐", self.fun, "#5fce89"),
        ]
        x = 11
        y = PET_H - 18
        for label, value, color in stats:
            c.create_text(x, y, text=label, fill="#203140", font=("Segoe UI", 7, "bold"), anchor="w")
            c.create_rectangle(x + 10, y - 5, x + 44, y - 1, fill="#d9e2e8", outline="")
            c.create_rectangle(x + 10, y - 5, x + 10 + int(34 * value / 100), y - 1, fill=color, outline="")
            x += 56

    def draw_bubble(self, c):
        if time.time() > self.message_until:
            return
        text = self.message
        font = ("Segoe UI", 10, "bold")
        text_w = max(48, min(118, len(text) * 8 + 16))
        x0 = (PET_W - text_w) // 2
        y0 = 8
        x1 = x0 + text_w
        y1 = 35
        c.create_rectangle(x0 + 7, y0, x1 - 7, y1, fill="#ffffff", outline="#2e6e9e", width=2)
        c.create_oval(x0, y0, x0 + 14, y1, fill="#ffffff", outline="#2e6e9e", width=2)
        c.create_oval(x1 - 14, y0, x1, y1, fill="#ffffff", outline="#2e6e9e", width=2)
        c.create_line(x0 + 7, y0, x1 - 7, y0, fill="#ffffff", width=2)
        c.create_line(x0 + 7, y1, x1 - 7, y1, fill="#ffffff", width=2)
        c.create_polygon(
            PET_W // 2 - 8,
            y1 - 1,
            PET_W // 2 + 2,
            y1 - 1,
            PET_W // 2 - 2,
            y1 + 10,
            fill="#ffffff",
            outline="#2e6e9e",
        )
        c.create_text(PET_W // 2, y0 + 14, text=text, fill="#203140", font=font)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    DesktopPet().run()
