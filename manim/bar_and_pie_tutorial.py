from manim import *

class BarGraphTutorial(Scene):
    def construct(self):
        # Data
        seasons = ["2020-21", "2021-22", "2022-23", "2023-24", "2024-25"]
        points = [25.0, 30.3, 28.9, 25.7, 24.4]

        # Table (smaller and left)
        headers = ["Season", "Points"]
        data = [[s, f"{p:.1f}"] for s, p in zip(seasons, points)]
        table = Table([headers] + data, include_outer_lines=True, h_buff=1.2, v_buff=0.4)
        table.scale(0.65)
        table.shift(LEFT * 4.5)

        # Axes
        axes = Axes(
            x_range=[0, 6, 1],
            y_range=[0, 35, 5],
            x_length=8,
            y_length=4,
            axis_config={"color": WHITE},
            x_axis_config={"include_numbers": False},  # 👈 disable numeric x labels
            y_axis_config={"include_numbers": True, "numbers_to_include": [0, 5, 10, 15, 20, 25, 30, 35]},
        ).shift(RIGHT * 2.8)

        # Labels
        x_label = Text("Season", font_size=24).next_to(axes.x_axis, DOWN, buff=1.1)
        y_label = Text("Points", font_size=24).next_to(axes.y_axis, UP, buff=0.4)  # now above axis

        # Draw table and axes
        self.play(Create(table))
        self.wait(0.5)
        self.play(Create(axes), Write(x_label), Write(y_label))
        self.wait(0.4)

        # X tick labels
        x_labels = VGroup()
        for i, season in enumerate(seasons, start=1):
            label = Text(season, font_size=20)
            label.next_to(axes.c2p(i, 0), DOWN, buff=0.6)
            label.rotate(-90 * DEGREES)
            x_labels.add(label)
            self.play(Write(label), run_time=0.15)

        self.wait(0.4)

        # Bars
        bar_width = 0.7
        colors = [BLUE, GREEN, ORANGE, PURPLE, TEAL]

        for i, (season, val) in enumerate(zip(seasons, points), start=1):
            bottom_pt = axes.c2p(i, 0)
            top_pt = axes.c2p(i, val)
            height = top_pt[1] - bottom_pt[1]

            bar = Rectangle(
                width=bar_width,
                height=height,
                fill_color=colors[(i - 1) % len(colors)],
                fill_opacity=0.85,
                stroke_width=0,
            ).move_to((bottom_pt + top_pt) / 2)

            value_text = Text(f"{val:.1f}", font_size=18)
            value_text.move_to(axes.c2p(i, val + 1.5))

            row = table.get_rows()[i]

            self.play(row.animate.set_color(YELLOW), run_time=0.25)
            self.play(GrowFromEdge(bar, edge=DOWN), FadeIn(value_text), run_time=0.8)
            self.play(row.animate.set_color(WHITE), run_time=0.25)
            self.wait(0.15)

        self.wait(4)


from manim import *
import math
import numpy as np

class PieChartTutorial(Scene):
    def make_wedge_polygon(self, center, radius, start_angle, angle_rad, n_points=40):
        pts = [center]
        thetas = np.linspace(start_angle, start_angle + angle_rad, n_points)
        for th in thetas:
            pts.append(center + radius * np.array([math.cos(th), math.sin(th), 0]))
        return Polygon(*pts)

    def construct(self):
        # --- Data ---
        seasons = ["2020-21", "2021-22", "2022-23", "2023-24", "2024-25"]
        points = [25.0, 30.3, 28.9, 25.7, 24.4]
        total = sum(points)
        angles_deg = [(p / total) * 360 for p in points]
        percents = [(p / total) * 100 for p in points]

        # --- Table with Angles column ---
        headers = ["Season", "Points", "Angle (°)"]
        table_data = [[s, f"{p:.1f}", ""] for s, p in zip(seasons, points)]
        table = Table(
            [headers] + table_data,
            include_outer_lines=True,
            h_buff=1.0,
            v_buff=0.4,
            element_to_mobject_config={"font_size": 24},
        ).scale(0.65)
        table.shift(LEFT * 4)
        self.play(Create(table))
        self.wait(0.3)

        # --- Show total (no addition animation) ---
        total_label = Text(f"Total Points = {total:.1f}", font_size=26).next_to(table, DOWN, buff=0.5)
        self.play(Write(total_label))
        self.wait(0.4)

        # --- Calculate angles and fill table cells ---
        for i, (season, p, angle_deg) in enumerate(zip(seasons, points, angles_deg), start=1):
            row = table.get_rows()[i]
            self.play(row.animate.set_color(YELLOW), run_time=0.25)

            # Position formula next to the specific row
            row_y = row.get_center()[1]
            formula = MathTex(
                f"({p:.1f} / {total:.1f}) \\times 360 = {angle_deg:.0f}^\\circ"
            ).scale(0.55)
            formula.move_to(np.array([table.get_right()[0] + 3.0, row_y, 0]))

            self.play(Write(formula), run_time=1.0)

            # Replace cell contents in the "Angle" column
            old_entries = table.get_entries((i + 1, 3))
            for old in old_entries:
                self.play(FadeOut(old), run_time=0.1)

            new_angle = MathTex(f"{angle_deg:.0f}^\\circ").scale(0.55)
            angle_cell = table.get_cell((i + 1, 3))
            new_angle.move_to(angle_cell.get_center())
            self.add(new_angle)

            self.wait(0.4)
            self.play(FadeOut(formula), row.animate.set_color(WHITE), run_time=0.2)

        self.wait(0.3)

        # --- Draw Pie Chart (right side) ---
        pie_center = RIGHT * 3
        pie_radius = 2.2
        colors = [BLUE, GREEN, ORANGE, PURPLE, TEAL]
        circle_outline = Circle(radius=pie_radius, color=WHITE).move_to(pie_center)
        self.play(Create(circle_outline))
        self.wait(0.2)

        # Proper sequential placement (no overlaps)
        start_angle = -PI / 2
        for i, (season, percent, angle_deg) in enumerate(zip(seasons, percents, angles_deg)):
            angle_rad = math.radians(angle_deg)
            mid_angle = start_angle + angle_rad / 2

            wedge_poly = self.make_wedge_polygon(pie_center, pie_radius, start_angle, angle_rad, n_points=48)
            wedge_poly.set_fill(colors[i % len(colors)], opacity=0.85)
            wedge_poly.set_stroke(WHITE, width=1.2)

            label_outside = Text(season, font_size=18, color=WHITE).move_to(
                pie_center + (pie_radius * 1.25) * np.array([math.cos(mid_angle), math.sin(mid_angle), 0])
            )
            label_inside = Text(f"{percent:.1f}%", font_size=16, color=BLACK).move_to(
                pie_center + (pie_radius * 0.58) * np.array([math.cos(mid_angle), math.sin(mid_angle), 0])
            )

            row = table.get_rows()[i + 1]
            self.play(row.animate.set_color(YELLOW), run_time=0.25)
            self.play(Create(wedge_poly), run_time=0.55)
            self.play(FadeIn(label_inside), FadeIn(label_outside), run_time=0.25)
            self.play(row.animate.set_color(WHITE), run_time=0.15)

            start_angle += angle_rad

        self.wait(4)
