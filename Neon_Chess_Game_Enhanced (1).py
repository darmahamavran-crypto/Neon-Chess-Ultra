import tkinter as tk
from tkinter import messagebox, Toplevel
import chess
import random
import math
import webbrowser

class NeonChessGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Neon Chess ULTRA - Epic Explosions")
        self.root.configure(bg="#050510")
        self.root.attributes('-fullscreen', True)

        self.board = chess.Board()
        self.selected_square = None
        self.valid_moves = []
        self.use_ai = False

        self.ai_levels = ["Easy", "Medium", "Hard"]
        self.ai_level_idx = 0

        self.piece_values = {
            chess.PAWN: 10, chess.KNIGHT: 30, chess.BISHOP: 30,
            chess.ROOK: 50, chess.QUEEN: 90, chess.KING: 900
        }

        self.unicode_pieces = {
            'P': '♙', 'N': '♘', 'B': '♗', 'R': '♖', 'Q': '♕',
            'p': '♟', 'n': '♞', 'b': '♝', 'r': '♜', 'q': '♛'
        }

        # Board themes (dark neon-friendly)
        self.board_themes = [
            {
                "name": "Deep Space",
                "light": "#1A1A2E", "dark": "#0F0F1A",
                "light_grain": "#252540", "dark_grain": "#080812",
                "border": "#000000", "bg_main": "#050510",
                "highlight": "#00FFCC"
            },
            {
                "name": "Neon Grid",
                "light": "#0D1B2A", "dark": "#050D15",
                "light_grain": "#1B2A3A", "dark_grain": "#02080F",
                "border": "#001018", "bg_main": "#020810",
                "highlight": "#00E5FF"
            },
            {
                "name": "Cyber Night",
                "light": "#1A0A2E", "dark": "#0D0518",
                "light_grain": "#2A1540", "dark_grain": "#08020F",
                "border": "#100020", "bg_main": "#080010",
                "highlight": "#FF00AA"
            }
        ]
        self.current_board_theme_idx = 0

        # Neon piece color schemes (multiple glowing styles)
        self.neon_schemes = [
            {
                "name": "Magenta / Cyan",
                "white_main": "#00E5FF",
                "white_glow": "#80F0FF",
                "white_core": "#E0FFFF",
                "white_shadow": "#0088AA",
                "black_main": "#FF00AA",
                "black_glow": "#FF66CC",
                "black_core": "#FFCCEE",
                "black_shadow": "#AA0066"
            },
            {
                "name": "Electric Blue / Hot Pink",
                "white_main": "#00BFFF",
                "white_glow": "#66D9FF",
                "white_core": "#E0F7FF",
                "white_shadow": "#006699",
                "black_main": "#FF1493",
                "black_glow": "#FF69B4",
                "black_core": "#FFB6C1",
                "black_shadow": "#990066"
            },
            {
                "name": "Lime / Violet",
                "white_main": "#39FF14",
                "white_glow": "#7FFF7F",
                "white_core": "#E0FFE0",
                "white_shadow": "#1A9900",
                "black_main": "#BF00FF",
                "black_glow": "#DA70FF",
                "black_core": "#F0D0FF",
                "black_shadow": "#660099"
            },
            {
                "name": "Orange / Aqua",
                "white_main": "#00FFCC",
                "white_glow": "#66FFE0",
                "white_core": "#E0FFF8",
                "white_shadow": "#009977",
                "black_main": "#FF6600",
                "black_glow": "#FF9933",
                "black_core": "#FFD0A0",
                "black_shadow": "#993300"
            },
            {
                "name": "Gold / Purple",
                "white_main": "#FFD700",
                "white_glow": "#FFE66D",
                "white_core": "#FFF8DC",
                "white_shadow": "#AA8800",
                "black_main": "#9B30FF",
                "black_glow": "#BF5FFF",
                "black_core": "#E8C0FF",
                "black_shadow": "#5500AA"
            },
            {
                "name": "Red / Ice Blue",
                "white_main": "#7DF9FF",
                "white_glow": "#B0FCFF",
                "white_core": "#E8FFFF",
                "white_shadow": "#0099AA",
                "black_main": "#FF0033",
                "black_glow": "#FF5577",
                "black_core": "#FFCCD0",
                "black_shadow": "#990022"
            }
        ]
        self.current_neon_idx = 0

        self.time_limit = 10 * 60
        self.white_time = self.time_limit
        self.black_time = self.time_limit
        self.timer_job = None

        # Particle system for explosions / check effects
        self.particles = []          # list of particle dicts
        self.animating = False
        self.anim_job = None

        self.root.update_idletasks()
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()

        board_side = min(screen_w - 20, screen_h - 260)
        self.square_size = int(board_side / 8)
        canvas_size = self.square_size * 8

        self.padding = 28
        total_canvas_w = canvas_size + (self.padding * 2)
        total_canvas_h = canvas_size + (self.padding * 2)

        # === Top UI ===
        self.top_frame = tk.Frame(root, bg="#050510")
        self.top_frame.pack(pady=(6, 2))

        self.black_timer_label = tk.Label(
            self.top_frame, text="Black: 10:00", font=("Segoe UI", 11, "bold"),
            bg="#0A0A1A", fg="#FF00AA", padx=18, pady=5, bd=1, relief="ridge"
        )
        self.black_timer_label.pack()

        self.black_captured_label = tk.Label(
            self.top_frame, text="Captured White: ", font=("Segoe UI Symbol", 13, "bold"),
            bg="#050510", fg="#FF66CC", pady=2
        )
        self.black_captured_label.pack()

        # Canvas
        self.canvas = tk.Canvas(
            root, width=total_canvas_w, height=total_canvas_h,
            bg="#050510", highlightthickness=0
        )
        self.canvas.pack(pady=2)

        # Bottom UI
        self.bottom_frame = tk.Frame(root, bg="#050510")
        self.bottom_frame.pack(pady=(2, 2))

        self.white_captured_label = tk.Label(
            self.bottom_frame, text="Captured Black: ", font=("Segoe UI Symbol", 13, "bold"),
            bg="#050510", fg="#00E5FF", pady=2
        )
        self.white_captured_label.pack()

        self.white_timer_label = tk.Label(
            self.bottom_frame, text="White: 10:00", font=("Segoe UI", 11, "bold"),
            bg="#0A0A1A", fg="#00E5FF", padx=18, pady=5, bd=1, relief="ridge"
        )
        self.white_timer_label.pack()

        # Telegram channel link (clickable) — exactly below bottom timer
        self.telegram_label = tk.Label(
            self.bottom_frame,
            text="✈ t.me/ShadeNovaz",
            font=("Segoe UI", 10, "bold"),
            bg="#050510",
            fg="#00E5FF",
            cursor="hand2",
            pady=3
        )
        self.telegram_label.pack()
        self.telegram_label.bind("<Button-1>", self.open_telegram)
        self.telegram_label.bind("<Enter>", lambda e: self.telegram_label.config(fg="#80F0FF", font=("Segoe UI", 10, "bold underline")))
        self.telegram_label.bind("<Leave>", lambda e: self.telegram_label.config(fg="#00E5FF", font=("Segoe UI", 10, "bold")))

        self.turn_label = tk.Label(
            root, text="Turn: White | Last Move: None", font=("Segoe UI", 10, "bold"),
            bg="#050510", fg="#88C0D0"
        )
        self.turn_label.pack(pady=2)

        # Controls
        self.controls_frame = tk.Frame(root, bg="#050510")
        self.controls_frame.pack(side="bottom", pady=8)

        btn_style = {
            "font": ("Segoe UI", 9, "bold"), "relief": "flat",
            "padx": 11, "pady": 5, "cursor": "hand2"
        }

        self.undo_btn = tk.Button(
            self.controls_frame, text="Undo", command=self.undo_move,
            bg="#1A1A3A", fg="#FFFFFF", **btn_style
        )
        self.undo_btn.pack(side="left", padx=3)

        self.ai_btn = tk.Button(
            self.controls_frame, text="VS AI: OFF", command=self.toggle_ai,
            bg="#2A2A4A", fg="#FFFFFF", **btn_style
        )
        self.ai_btn.pack(side="left", padx=3)

        self.ai_level_btn = tk.Button(
            self.controls_frame, text="AI: Easy", command=self.change_ai_level,
            bg="#4A2A3A", fg="#FFFFFF", **btn_style
        )
        self.ai_level_btn.pack(side="left", padx=3)

        self.board_theme_btn = tk.Button(
            self.controls_frame, text="Board Theme", command=self.change_board_theme,
            bg="#1A3A2A", fg="#FFFFFF", **btn_style
        )
        self.board_theme_btn.pack(side="left", padx=3)

        self.neon_btn = tk.Button(
            self.controls_frame, text="Neon: Magenta / Cyan", command=self.change_neon,
            bg="#3A1A4A", fg="#FF66CC", **btn_style
        )
        self.neon_btn.pack(side="left", padx=3)

        self.restart_btn = tk.Button(
            self.controls_frame, text="Restart", command=self.reset_game,
            bg="#1A3A4A", fg="#FFFFFF", **btn_style
        )
        self.restart_btn.pack(side="left", padx=3)

        self.exit_btn = tk.Button(
            self.controls_frame, text="Exit", command=root.destroy,
            bg="#4A1A1A", fg="#FFFFFF", **btn_style
        )
        self.exit_btn.pack(side="left", padx=3)

        self.canvas.bind("<Button-1>", self.on_square_click)
        self.draw_board()
        self.update_captured_pieces()
        self.start_timer()

    # ─────────────────────────────────────────────
    #  PARTICLE / EXPLOSION SYSTEM
    # ─────────────────────────────────────────────
    def _square_center(self, square):
        """Return canvas (x, y) of the center of a chess square."""
        col = chess.square_file(square)
        row = 7 - chess.square_rank(square)
        cx = self.padding + col * self.square_size + self.square_size / 2
        cy = self.padding + row * self.square_size + self.square_size / 2
        return cx, cy

    def spawn_explosion(self, square, color_main, color_glow, color_core,
                        intensity="normal"):
        """
        Create a colorful medium-sized neon particle explosion at the given square.
        intensity: "normal" (capture) or "check" (around king)
        """
        cx, cy = self._square_center(square)
        neon = self.neon_schemes[self.current_neon_idx]

        # Extra rainbow-ish colors for more spectacular effect
        extra_colors = [
            "#FF0040", "#FF00FF", "#8000FF", "#0040FF", "#00FFFF",
            "#00FF80", "#80FF00", "#FFFF00", "#FF8000", "#FFFFFF",
            neon["white_main"], neon["white_glow"], neon["white_core"],
            neon["black_main"], neon["black_glow"], neon["black_core"]
        ]

        if intensity == "check":
            n_particles = 55
            speed_range = (2.5, 7.5)
            life_range = (18, 38)
            size_range = (2.0, 5.5)
            colors = [color_main, color_glow, color_core] + extra_colors
            flash_count = 10
        else:
            # Medium colorful capture explosions
            n_particles = 65
            speed_range = (2.5, 8.5)
            life_range = (16, 40)
            size_range = (2.2, 6.5)
            colors = [color_main, color_glow, color_core] + extra_colors
            flash_count = 12

        for _ in range(n_particles):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(*speed_range)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            life = random.randint(*life_range)
            size = random.uniform(*size_range)
            color = random.choice(colors)
            # random offset from center
            ox = random.uniform(-8, 8)
            oy = random.uniform(-8, 8)

            ptype = random.choices(
                ["dot", "spark", "ring", "star"],
                weights=[0.45, 0.30, 0.15, 0.10]
            )[0]

            self.particles.append({
                "x": cx + ox,
                "y": cy + oy,
                "vx": vx,
                "vy": vy,
                "life": life,
                "max_life": life,
                "size": size,
                "color": color,
                "glow": random.choice([color_glow, color, "#FFFFFF"]),
                "type": ptype
            })

        # central bright flash + secondary shockwave rings
        for _ in range(flash_count):
            self.particles.append({
                "x": cx + random.uniform(-5, 5),
                "y": cy + random.uniform(-5, 5),
                "vx": random.uniform(-1.8, 1.8),
                "vy": random.uniform(-1.8, 1.8),
                "life": random.randint(9, 18),
                "max_life": 18,
                "size": random.uniform(4.5, 9),
                "color": color_core,
                "glow": color_glow,
                "type": "flash"
            })

        # Extra expanding shockwave rings (medium)
        for i in range(3):
            self.particles.append({
                "x": cx,
                "y": cy,
                "vx": 0,
                "vy": 0,
                "life": 20 + i * 5,
                "max_life": 20 + i * 5,
                "size": 6 + i * 5,
                "color": random.choice([color_main, color_glow, "#FFFFFF"]),
                "glow": color_glow,
                "type": "shockwave",
                "expand": 1.4 + i * 0.3
            })

        if not self.animating:
            self.animating = True
            self._animate_particles()

    def _animate_particles(self):
        """Update particle physics and redraw."""
        if not self.particles:
            self.animating = False
            self.anim_job = None
            self.draw_board()
            return

        alive = []
        for p in self.particles:
            if p["type"] == "shockwave":
                # Expanding rings stay centered, just grow and fade
                p["size"] += p.get("expand", 2.0)
            else:
                p["x"] += p["vx"]
                p["y"] += p["vy"]
                # friction / drag
                p["vx"] *= 0.93
                p["vy"] *= 0.93
                # slight gravity for realism
                p["vy"] += 0.07
            p["life"] -= 1
            if p["life"] > 0:
                alive.append(p)
        self.particles = alive

        self.draw_board()
        self._draw_particles()

        self.anim_job = self.root.after(26, self._animate_particles)

    def _draw_particles(self):
        """Draw all active particles on the canvas (on top of board)."""
        for p in self.particles:
            t = p["life"] / p["max_life"]          # 1 → 0
            size = p["size"] * (0.35 + 0.65 * t)

            if p["type"] == "flash":
                r = size * (1.3 + (1 - t) * 1.0)
                self.canvas.create_oval(
                    p["x"] - r, p["y"] - r, p["x"] + r, p["y"] + r,
                    fill="", outline=p["color"], width=max(1, 3.0 * t)
                )
                self.canvas.create_oval(
                    p["x"] - r * 0.5, p["y"] - r * 0.5,
                    p["x"] + r * 0.5, p["y"] + r * 0.5,
                    fill="", outline=p["glow"], width=max(1, 2.2 * t)
                )
                # extra bright core
                self.canvas.create_oval(
                    p["x"] - r * 0.25, p["y"] - r * 0.25,
                    p["x"] + r * 0.25, p["y"] + r * 0.25,
                    fill=p["color"], outline=""
                )
            elif p["type"] == "shockwave":
                r = p["size"]
                w = max(1.5, 4.5 * t)
                self.canvas.create_oval(
                    p["x"] - r, p["y"] - r, p["x"] + r, p["y"] + r,
                    fill="", outline=p["color"], width=w
                )
                self.canvas.create_oval(
                    p["x"] - r * 0.92, p["y"] - r * 0.92,
                    p["x"] + r * 0.92, p["y"] + r * 0.92,
                    fill="", outline=p["glow"], width=max(1, w * 0.6)
                )
            elif p["type"] == "ring":
                r = size * (1.0 + (1 - t) * 1.8)
                self.canvas.create_oval(
                    p["x"] - r, p["y"] - r, p["x"] + r, p["y"] + r,
                    fill="", outline=p["color"], width=max(1, 2.2 * t)
                )
            elif p["type"] == "spark":
                length = size * 2.8
                nx = p["vx"] / (abs(p["vx"]) + abs(p["vy"]) + 0.001)
                ny = p["vy"] / (abs(p["vx"]) + abs(p["vy"]) + 0.001)
                self.canvas.create_line(
                    p["x"] - nx * length, p["y"] - ny * length,
                    p["x"] + nx * length, p["y"] + ny * length,
                    fill=p["color"], width=max(1.5, size * 0.9)
                )
                self.canvas.create_line(
                    p["x"] - nx * length * 0.65, p["y"] - ny * length * 0.65,
                    p["x"] + nx * length * 0.65, p["y"] + ny * length * 0.65,
                    fill=p["glow"], width=max(1, size * 0.5)
                )
            elif p["type"] == "star":
                # 4-point star sparkle
                r = size * 1.4
                pts = [
                    p["x"], p["y"] - r,
                    p["x"] + r * 0.35, p["y"] - r * 0.35,
                    p["x"] + r, p["y"],
                    p["x"] + r * 0.35, p["y"] + r * 0.35,
                    p["x"], p["y"] + r,
                    p["x"] - r * 0.35, p["y"] + r * 0.35,
                    p["x"] - r, p["y"],
                    p["x"] - r * 0.35, p["y"] - r * 0.35
                ]
                self.canvas.create_polygon(
                    pts, fill="", outline=p["color"], width=max(1.5, 2.0 * t)
                )
                self.canvas.create_oval(
                    p["x"] - size * 0.4, p["y"] - size * 0.4,
                    p["x"] + size * 0.4, p["y"] + size * 0.4,
                    fill=p["glow"], outline=""
                )
            else:  # dot
                r = size
                # outer glow
                self.canvas.create_oval(
                    p["x"] - r * 1.9, p["y"] - r * 1.9,
                    p["x"] + r * 1.9, p["y"] + r * 1.9,
                    fill="", outline=p["glow"], width=max(1, 2.0 * t)
                )
                # core
                self.canvas.create_oval(
                    p["x"] - r, p["y"] - r, p["x"] + r, p["y"] + r,
                    fill=p["color"], outline=""
                )
                # tiny white highlight
                self.canvas.create_oval(
                    p["x"] - r * 0.35, p["y"] - r * 0.35,
                    p["x"] + r * 0.35, p["y"] + r * 0.35,
                    fill="#FFFFFF", outline=""
                )

    def trigger_capture_explosion(self, square, captured_piece):
        """Called when a piece is captured."""
        neon = self.neon_schemes[self.current_neon_idx]
        is_white = captured_piece.color == chess.WHITE
        if is_white:
            main, glow, core = neon["white_main"], neon["white_glow"], neon["white_core"]
        else:
            main, glow, core = neon["black_main"], neon["black_glow"], neon["black_core"]
        self.spawn_explosion(square, main, glow, core, intensity="normal")

    def trigger_check_effect(self):
        """Beautiful pulse / spark explosion around the king that is in check."""
        if not self.board.is_check():
            return
        king_sq = self.board.king(self.board.turn)
        if king_sq is None:
            return
        neon = self.neon_schemes[self.current_neon_idx]
        # Use the color of the side that is in check (the threatened king)
        if self.board.turn == chess.WHITE:
            main, glow, core = neon["white_main"], neon["white_glow"], neon["white_core"]
        else:
            main, glow, core = neon["black_main"], neon["black_glow"], neon["black_core"]
        self.spawn_explosion(king_sq, main, glow, core, intensity="check")

    # ─────────────────────────────────────────────
    #  CAPTURED PIECES / TIMER / UI
    # ─────────────────────────────────────────────
    def update_captured_pieces(self):
        initial_pieces = {
            'P': 8, 'N': 2, 'B': 2, 'R': 2, 'Q': 1,
            'p': 8, 'n': 2, 'b': 2, 'r': 2, 'q': 1
        }
        current_pieces = {k: 0 for k in initial_pieces}
        for square in chess.SQUARES:
            piece = self.board.piece_at(square)
            if piece and piece.piece_type != chess.KING:
                symbol = piece.symbol()
                if symbol in current_pieces:
                    current_pieces[symbol] += 1

        captured_white = "".join(
            self.unicode_pieces[p] * (initial_pieces[p] - current_pieces[p])
            for p in ['Q', 'R', 'B', 'N', 'P'] if initial_pieces[p] > current_pieces[p]
        )
        captured_black = "".join(
            self.unicode_pieces[p] * (initial_pieces[p] - current_pieces[p])
            for p in ['q', 'r', 'b', 'n', 'p'] if initial_pieces[p] > current_pieces[p]
        )

        self.black_captured_label.config(text=f"Captured White: {captured_white}")
        self.white_captured_label.config(text=f"Captured Black: {captured_black}")

    def start_timer(self):
        if self.timer_job:
            self.root.after_cancel(self.timer_job)
        self.update_timer()

    def update_timer(self):
        if self.board.is_game_over():
            return
        if self.board.turn == chess.WHITE:
            self.white_time -= 1
            if self.white_time <= 0:
                messagebox.showinfo("Game Over", "White's time is up! Black wins.")
                self.reset_game()
                return
        else:
            self.black_time -= 1
            if self.black_time <= 0:
                messagebox.showinfo("Game Over", "Black's time is up! White wins.")
                self.reset_game()
                return
        self.update_timer_labels()
        self.timer_job = self.root.after(1000, self.update_timer)

    def update_timer_labels(self):
        w_min, w_sec = divmod(self.white_time, 60)
        b_min, b_sec = divmod(self.black_time, 60)
        neon = self.neon_schemes[self.current_neon_idx]
        self.white_timer_label.config(
            text=f"White: {w_min:02d}:{w_sec:02d}",
            fg=neon["white_main"]
        )
        self.black_timer_label.config(
            text=f"Black: {b_min:02d}:{b_sec:02d}",
            fg=neon["black_main"]
        )
        last_move_str = self.board.peek().uci() if self.board.move_stack else "None"
        turn_str = "White" if self.board.turn == chess.WHITE else "Black"
        self.turn_label.config(text=f"Turn: {turn_str} | Last Move: {last_move_str}")

    def open_telegram(self, event=None):
        """Open the Telegram channel when the label is clicked."""
        webbrowser.open("https://t.me/ShadeNovaz")

    def undo_move(self):
        if self.board.move_stack:
            self.board.pop()
            if self.use_ai and self.board.move_stack:
                self.board.pop()
            self.selected_square = None
            self.valid_moves = []
            self.particles.clear()
            self.animating = False
            if self.anim_job:
                self.root.after_cancel(self.anim_job)
                self.anim_job = None
            self.draw_board()
            self.update_captured_pieces()
            self.update_timer_labels()

    def toggle_ai(self):
        self.use_ai = not self.use_ai
        self.ai_btn.config(text=f"VS AI: {'ON' if self.use_ai else 'OFF'}")

    def change_ai_level(self):
        self.ai_level_idx = (self.ai_level_idx + 1) % len(self.ai_levels)
        self.ai_level_btn.config(text=f"AI: {self.ai_levels[self.ai_level_idx]}")

    def change_board_theme(self):
        self.current_board_theme_idx = (self.current_board_theme_idx + 1) % len(self.board_themes)
        theme = self.board_themes[self.current_board_theme_idx]
        bg = theme["bg_main"]
        for w in [self.root, self.top_frame, self.bottom_frame,
                  self.controls_frame, self.turn_label, self.canvas,
                  self.black_captured_label, self.white_captured_label,
                  self.telegram_label]:
            w.configure(bg=bg)
        self.draw_board()

    def change_neon(self):
        self.current_neon_idx = (self.current_neon_idx + 1) % len(self.neon_schemes)
        neon = self.neon_schemes[self.current_neon_idx]
        self.neon_btn.config(
            text=f"Neon: {neon['name']}",
            fg=neon["black_main"]
        )
        self.black_captured_label.config(fg=neon["black_glow"])
        self.white_captured_label.config(fg=neon["white_glow"])
        self.telegram_label.config(fg=neon["white_main"])
        self.update_timer_labels()
        self.draw_board()

    def evaluate_board(self):
        if self.board.is_checkmate():
            return -9999 if self.board.turn == chess.BLACK else 9999
        if self.board.is_game_over():
            return 0
        score = 0
        for square in chess.SQUARES:
            piece = self.board.piece_at(square)
            if piece:
                val = self.piece_values.get(piece.piece_type, 0)
                score += val if piece.color == chess.BLACK else -val
        return score

    def minimax(self, depth, alpha, beta, is_maximizing):
        if depth == 0 or self.board.is_game_over():
            return self.evaluate_board()
        legal_moves = list(self.board.legal_moves)
        if is_maximizing:
            max_eval = -float('inf')
            for move in legal_moves:
                self.board.push(move)
                eval_score = self.minimax(depth - 1, alpha, beta, False)
                self.board.pop()
                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break
            return max_eval
        else:
            min_eval = float('inf')
            for move in legal_moves:
                self.board.push(move)
                eval_score = self.minimax(depth - 1, alpha, beta, True)
                self.board.pop()
                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break
            return min_eval

    def get_best_ai_move(self):
        legal_moves = list(self.board.legal_moves)
        if not legal_moves:
            return None
        level = self.ai_levels[self.ai_level_idx]
        if level == "Easy":
            return random.choice(legal_moves)
        elif level == "Medium":
            good = [m for m in legal_moves if self.board.is_capture(m) or self.board.gives_check(m)]
            return random.choice(good) if good else random.choice(legal_moves)
        else:
            best_move, best_value = None, -float('inf')
            random.shuffle(legal_moves)
            for move in legal_moves:
                self.board.push(move)
                val = self.minimax(2, -float('inf'), float('inf'), False)
                self.board.pop()
                if val > best_value:
                    best_value, best_move = val, move
            return best_move or random.choice(legal_moves)

    def make_ai_move(self):
        if self.board.is_game_over():
            return
        move = self.get_best_ai_move()
        if move:
            # Detect capture before pushing
            captured = self.board.piece_at(move.to_square)
            is_en_passant = self.board.is_en_passant(move)
            if is_en_passant:
                # captured pawn is behind the destination
                ep_sq = move.to_square + (-8 if self.board.turn == chess.WHITE else 8)
                captured = self.board.piece_at(ep_sq)
                capture_sq = ep_sq
            else:
                capture_sq = move.to_square

            self.board.push(move)

            if captured:
                self.trigger_capture_explosion(capture_sq, captured)

            self.check_game_status()
            # Check effect after the move (if opponent is now in check)
            if self.board.is_check() and not self.board.is_checkmate():
                self.trigger_check_effect()

            self.draw_board()
            self.update_captured_pieces()
            self.update_timer_labels()

    def choose_promotion_piece(self):
        selected = [chess.QUEEN]
        dialog = Toplevel(self.root)
        dialog.title("Promote Pawn")
        dialog.configure(bg="#0A0A1A")
        dialog.geometry("320x160")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        tk.Label(
            dialog, text="Choose Promotion Piece:",
            font=("Segoe UI", 11, "bold"), bg="#0A0A1A", fg="#EAEAEA"
        ).pack(pady=16)
        btn_frame = tk.Frame(dialog, bg="#0A0A1A")
        btn_frame.pack(pady=5)

        def select(p):
            selected[0] = p
            dialog.destroy()

        for name, p in [
            ("Queen", chess.QUEEN), ("Rook", chess.ROOK),
            ("Bishop", chess.BISHOP), ("Knight", chess.KNIGHT)
        ]:
            tk.Button(
                btn_frame, text=name, command=lambda p=p: select(p),
                bg="#2A1A4A", fg="#FFF", font=("Segoe UI", 9, "bold"),
                relief="flat", padx=10, pady=5
            ).pack(side="left", padx=4)
        self.root.wait_window(dialog)
        return selected[0]

    def draw_board(self):
        self.canvas.delete("all")
        pad = self.padding
        theme = self.board_themes[self.current_board_theme_idx]
        neon = self.neon_schemes[self.current_neon_idx]
        sz = self.square_size
        total_w = pad * 2 + sz * 8

        # Outer neon frame
        self.canvas.create_rectangle(0, 0, total_w, total_w, fill="#000000", outline="")
        self.canvas.create_rectangle(
            3, 3, total_w - 3, total_w - 3,
            fill="", outline=neon["black_main"], width=2
        )
        self.canvas.create_rectangle(
            6, 6, total_w - 6, total_w - 6,
            fill="", outline=neon["white_main"], width=1
        )
        self.canvas.create_rectangle(
            pad - 6, pad - 6, total_w - pad + 6, total_w - pad + 6,
            fill=theme["border"], outline=""
        )

        for row in range(8):
            for col in range(8):
                sq = chess.square(col, 7 - row)
                is_dark = (row + col) % 2 == 1
                color = theme["dark"] if is_dark else theme["light"]
                grain = theme["dark_grain"] if is_dark else theme["light_grain"]

                x1 = pad + col * sz
                y1 = pad + row * sz
                x2 = x1 + sz
                y2 = y1 + sz

                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="")

                # subtle grain / noise
                random.seed(sq * 31 + 7)
                for _ in range(6):
                    gy = random.randint(int(y1) + 2, int(y2) - 2)
                    self.canvas.create_line(
                        x1 + 1, gy, x2 - 1, gy + random.randint(-3, 3),
                        fill=grain, width=1
                    )

                # selection / valid move highlights
                if self.selected_square == sq:
                    self.canvas.create_rectangle(
                        x1 + 2, y1 + 2, x2 - 2, y2 - 2,
                        outline=theme["highlight"], width=3
                    )
                    self.canvas.create_rectangle(
                        x1 + 5, y1 + 5, x2 - 5, y2 - 5,
                        outline=theme["highlight"], width=1
                    )

                if sq in self.valid_moves:
                    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
                    if self.board.piece_at(sq):
                        self.canvas.create_rectangle(
                            x1 + 2, y1 + 2, x2 - 2, y2 - 2,
                            outline=theme["highlight"], width=3
                        )
                    else:
                        r = sz * 0.14
                        self.canvas.create_oval(
                            cx - r, cy - r, cx + r, cy + r,
                            fill=theme["highlight"], outline=""
                        )

                piece = self.board.piece_at(sq)
                if piece:
                    self.draw_neon_piece(x1, y1, piece, neon)

        # draw particles on top if any
        if self.particles:
            self._draw_particles()

    def _neon_colors(self, is_white, neon):
        if is_white:
            return (
                neon["white_main"],
                neon["white_glow"],
                neon["white_core"],
                neon["white_shadow"]
            )
        return (
            neon["black_main"],
            neon["black_glow"],
            neon["black_core"],
            neon["black_shadow"]
        )

    def _glow_outline(self, points, main, glow, width=2.5):
        """Draw a soft neon glow + main outline for a polygon."""
        # outer soft glow
        self.canvas.create_polygon(
            points, fill="", outline=glow, width=width + 3
        )
        # main neon line
        self.canvas.create_polygon(
            points, fill="", outline=main, width=width
        )

    def _glow_oval(self, x1, y1, x2, y2, main, glow, width=2.2):
        self.canvas.create_oval(x1, y1, x2, y2, fill="", outline=glow, width=width + 2.5)
        self.canvas.create_oval(x1, y1, x2, y2, fill="", outline=main, width=width)

    def _glow_rect(self, x1, y1, x2, y2, main, glow, width=2.0):
        self.canvas.create_rectangle(x1, y1, x2, y2, fill="", outline=glow, width=width + 2)
        self.canvas.create_rectangle(x1, y1, x2, y2, fill="", outline=main, width=width)

    def draw_neon_piece(self, x, y, piece, neon):
        """Draw glowing neon Staunton-style pieces."""
        sz = self.square_size
        cx = x + sz / 2
        cy = y + sz / 2 + 1
        s = sz / 64.0

        is_white = piece.color == chess.WHITE
        main, glow, core, shadow = self._neon_colors(is_white, neon)
        ptype = piece.piece_type

        # soft ground glow (stronger)
        self.canvas.create_oval(
            cx - 22 * s, cy + 13 * s, cx + 22 * s, cy + 26 * s,
            fill="", outline=shadow, width=5
        )
        self.canvas.create_oval(
            cx - 14 * s, cy + 16 * s, cx + 14 * s, cy + 23 * s,
            fill="", outline=glow, width=2
        )

        # ========== PAWN ==========
        if ptype == chess.PAWN:
            # body
            self._glow_oval(cx - 11 * s, cy - 1 * s, cx + 11 * s, cy + 13 * s, main, glow, 2.0)
            # neck
            self._glow_oval(cx - 5.5 * s, cy - 10 * s, cx + 5.5 * s, cy + 1 * s, main, glow, 1.8)
            # head
            self._glow_oval(cx - 8 * s, cy - 22 * s, cx + 8 * s, cy - 6 * s, main, glow, 2.2)
            # core highlight
            self.canvas.create_arc(
                cx - 5 * s, cy - 20 * s, cx + 5 * s, cy - 9 * s,
                start=40, extent=110, outline=core, width=1.5, style="arc"
            )

        # ========== ROOK ==========
        elif ptype == chess.ROOK:
            # body
            self._glow_rect(cx - 11 * s, cy - 5 * s, cx + 11 * s, cy + 12 * s, main, glow, 2.0)
            # crown base
            self._glow_rect(cx - 14 * s, cy - 18 * s, cx + 14 * s, cy - 6 * s, main, glow, 2.0)
            # battlements
            for dx in [-11, -4, 4, 11]:
                self._glow_rect(
                    cx + (dx - 3) * s, cy - 25 * s,
                    cx + (dx + 3) * s, cy - 17 * s,
                    main, glow, 1.6
                )
            # horizontal neon lines
            self.canvas.create_line(
                cx - 12 * s, cy + 3 * s, cx + 12 * s, cy + 3 * s,
                fill=glow, width=2
            )
            self.canvas.create_line(
                cx - 12 * s, cy + 3 * s, cx + 12 * s, cy + 3 * s,
                fill=main, width=1.2
            )

        # ========== KNIGHT ==========
        elif ptype == chess.KNIGHT:
            body_pts = [
                cx - 12 * s, cy + 11 * s,
                cx - 15 * s, cy + 2 * s,
                cx - 14 * s, cy - 6 * s,
                cx - 10 * s, cy - 14 * s,
                cx - 2 * s, cy - 21 * s,
                cx + 7 * s, cy - 20 * s,
                cx + 13 * s, cy - 12 * s,
                cx + 11 * s, cy - 2 * s,
                cx + 12 * s, cy + 11 * s
            ]
            self._glow_outline(body_pts, main, glow, 2.3)
            # mane / ear
            ear = [
                cx - 1 * s, cy - 18 * s,
                cx + 4 * s, cy - 26 * s,
                cx + 8 * s, cy - 20 * s,
                cx + 5 * s, cy - 15 * s
            ]
            self._glow_outline(ear, main, glow, 1.8)
            # eye
            self.canvas.create_oval(
                cx - 1 * s, cy - 13 * s, cx + 3 * s, cy - 9 * s,
                fill="", outline=core, width=1.5
            )
            # nose line
            self.canvas.create_line(
                cx - 9 * s, cy - 5 * s, cx - 3 * s, cy - 2 * s,
                fill=glow, width=2
            )

        # ========== BISHOP ==========
        elif ptype == chess.BISHOP:
            # body
            self._glow_oval(cx - 11 * s, cy - 6 * s, cx + 11 * s, cy + 12 * s, main, glow, 2.0)
            # neck
            self._glow_oval(cx - 5 * s, cy - 14 * s, cx + 5 * s, cy - 4 * s, main, glow, 1.7)
            # mitre
            self._glow_oval(cx - 7.5 * s, cy - 26 * s, cx + 7.5 * s, cy - 11 * s, main, glow, 2.2)
            # slit
            self.canvas.create_line(
                cx, cy - 25 * s, cx, cy - 14 * s,
                fill=glow, width=2.5
            )
            self.canvas.create_line(
                cx, cy - 25 * s, cx, cy - 14 * s,
                fill=main, width=1.3
            )
            # top ball
            self._glow_oval(cx - 3.5 * s, cy - 31 * s, cx + 3.5 * s, cy - 24 * s, main, glow, 1.8)
            # diagonal line
            self.canvas.create_line(
                cx - 4 * s, cy - 3 * s, cx + 4 * s, cy + 4 * s,
                fill=glow, width=2
            )

        # ========== QUEEN ==========
        elif ptype == chess.QUEEN:
            # body
            self._glow_oval(cx - 12 * s, cy - 2 * s, cx + 12 * s, cy + 12 * s, main, glow, 2.0)
            # crown
            crown = [
                cx - 14 * s, cy + 2 * s,
                cx - 15 * s, cy - 8 * s,
                cx - 8 * s, cy - 0 * s,
                cx - 5 * s, cy - 15 * s,
                cx, cy - 2 * s,
                cx + 5 * s, cy - 15 * s,
                cx + 8 * s, cy - 0 * s,
                cx + 15 * s, cy - 8 * s,
                cx + 14 * s, cy + 2 * s
            ]
            self._glow_outline(crown, main, glow, 2.2)
            # crown balls
            for dx, dy in [(-14, -8), (-5, -14), (0, -2), (5, -14), (14, -8)]:
                self._glow_oval(
                    cx + (dx - 2.2) * s, cy + (dy - 2.2) * s,
                    cx + (dx + 2.2) * s, cy + (dy + 2.2) * s,
                    main, glow, 1.5
                )
            # core arc
            self.canvas.create_arc(
                cx - 6 * s, cy - 8 * s, cx + 6 * s, cy + 2 * s,
                start=30, extent=120, outline=core, width=1.4, style="arc"
            )

        # ========== KING ==========
        elif ptype == chess.KING:
            # body
            self._glow_oval(cx - 13 * s, cy - 3 * s, cx + 13 * s, cy + 12 * s, main, glow, 2.0)
            # crown base
            self._glow_rect(cx - 9 * s, cy - 15 * s, cx + 9 * s, cy - 5 * s, main, glow, 1.8)
            # cross - vertical
            self._glow_rect(cx - 2 * s, cy - 28 * s, cx + 2 * s, cy - 14 * s, main, glow, 1.8)
            # cross - horizontal
            self._glow_rect(cx - 6 * s, cy - 23.5 * s, cx + 6 * s, cy - 19.5 * s, main, glow, 1.8)
            # core lines
            self.canvas.create_line(
                cx, cy - 27 * s, cx, cy - 15 * s,
                fill=core, width=1.2
            )
            self.canvas.create_line(
                cx - 5 * s, cy - 21.5 * s, cx + 5 * s, cy - 21.5 * s,
                fill=core, width=1.2
            )

    def on_square_click(self, event):
        col = int((event.x - self.padding) // self.square_size)
        row = int((event.y - self.padding) // self.square_size)
        if 0 <= col < 8 and 0 <= row < 8:
            clicked = chess.square(col, 7 - row)
            if self.selected_square is None:
                piece = self.board.piece_at(clicked)
                if piece and piece.color == self.board.turn:
                    self.selected_square = clicked
                    self.valid_moves = [
                        m.to_square for m in self.board.legal_moves
                        if m.from_square == self.selected_square
                    ]
            else:
                move = chess.Move(self.selected_square, clicked)
                moving = self.board.piece_at(self.selected_square)
                if moving and moving.piece_type == chess.PAWN and chess.square_rank(clicked) in (0, 7):
                    temp = chess.Move(self.selected_square, clicked, promotion=chess.QUEEN)
                    if temp in self.board.legal_moves:
                        move.promotion = self.choose_promotion_piece()

                if move in self.board.legal_moves:
                    # Detect capture before pushing the move
                    captured = self.board.piece_at(move.to_square)
                    is_en_passant = self.board.is_en_passant(move)
                    if is_en_passant:
                        ep_sq = move.to_square + (-8 if self.board.turn == chess.WHITE else 8)
                        captured = self.board.piece_at(ep_sq)
                        capture_sq = ep_sq
                    else:
                        capture_sq = move.to_square

                    self.board.push(move)
                    self.update_timer_labels()
                    self.update_captured_pieces()

                    if captured:
                        self.trigger_capture_explosion(capture_sq, captured)

                    self.check_game_status()

                    # Check effect (if the opponent is now in check)
                    if self.board.is_check() and not self.board.is_checkmate():
                        self.trigger_check_effect()

                    if self.use_ai and not self.board.is_game_over():
                        self.root.after(350, self.make_ai_move)

                self.selected_square = None
                self.valid_moves = []
            self.draw_board()

    def check_game_status(self):
        if self.board.is_checkmate():
            winner = "Black" if self.board.turn == chess.WHITE else "White"
            messagebox.showinfo("Game Over", f"Checkmate! {winner} wins.")
            self.reset_game()
        elif self.board.is_game_over():
            messagebox.showinfo("Game Over", "Draw!")
            self.reset_game()

    def reset_game(self):
        if self.timer_job:
            self.root.after_cancel(self.timer_job)
        if self.anim_job:
            self.root.after_cancel(self.anim_job)
            self.anim_job = None
        self.particles.clear()
        self.animating = False
        self.board.reset()
        self.white_time = self.time_limit
        self.black_time = self.time_limit
        self.selected_square = None
        self.valid_moves = []
        self.update_timer_labels()
        self.draw_board()
        self.update_captured_pieces()
        self.start_timer()


if __name__ == "__main__":
    root = tk.Tk()
    game = NeonChessGame(root)
    root.mainloop()
