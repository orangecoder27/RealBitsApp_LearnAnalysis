from manim import *
import numpy as np
from sklearn.linear_model import LinearRegression

class RegressionTutorial(Scene):
    def construct(self):
        # === Data ===
        seasons = ["2015-16","2016-17","2017-18","2018-19","2019-20",
                   "2020-21","2021-22","2022-23","2023-24","2024-25"]
        X = np.array([14.9,13.5,14.3,14.0,13.1,12.0,13.8,15.3,12.8,12.5]).reshape(-1,1)
        y = np.array([8.6,8.3,8.6,8.1,7.4,7.1,8.6,8.9,7.5,7.2])

        # === Table ===
        table_data = [["Season","2PA","2PS"]] + [[s, str(a), str(b)] for s, a, b in zip(seasons, X.flatten(), y)]
        table = Table(table_data, include_outer_lines=True, h_buff=1.0)
        table.scale(0.5).to_edge(LEFT)
        self.play(Create(table))
        self.wait(0.5)

        # === Regression computation ===
        model = LinearRegression().fit(X, y)
        slope = model.coef_[0]
        intercept = model.intercept_

        # === Axes ===
        axes = Axes(
            x_range=[11.5, 15.5, 0.5],
            y_range=[6.5, 9.5, 0.5],
            x_length=6,
            y_length=4,
            axis_config={"include_numbers": True, "font_size": 24},
            tips=False
        )
        axes.shift(RIGHT * 3)

        x_label = Text("2 Pointers Attempted", font_size=26).next_to(axes.x_axis, DOWN, buff=0.5)
        y_label = Text("2 Pointers Scored", font_size=26).next_to(axes.y_axis, UP, buff=0.3).shift(RIGHT * 0.3)
        self.play(Create(axes), Write(x_label), Write(y_label))
        self.wait(0.5)

        # === Scatter points ===
        dots = []
        for xi, yi in zip(X.flatten(), y):
            dot = Dot(axes.c2p(xi, yi), color=BLUE)
            dots.append(dot)
        self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.15))
        self.wait(0.5)

        # === Regression line ===
        x_vals = np.linspace(11.5, 15.5, 100)
        y_vals = slope * x_vals + intercept
        line = axes.plot_line_graph(x_vals, y_vals, add_vertex_dots=False, line_color=YELLOW)
        self.play(Create(line), run_time=2)
        self.wait(0.5)

        # === Residuals (Error Lines) ===
        residual_lines = []
        for xi, yi in zip(X.flatten(), y):
            y_pred = slope * xi + intercept
            start = axes.c2p(xi, yi)
            end = axes.c2p(xi, y_pred)
            line_segment = DashedLine(start, end, color=RED, stroke_width=2)
            residual_lines.append(line_segment)

        self.play(LaggedStart(*[Create(line) for line in residual_lines], lag_ratio=0.2))
        self.wait(1)

        # === Formula display ===
        eq = MathTex(
            r"\hat{y} = %.2f x + %.2f" % (slope, intercept),
            font_size=36
        ).next_to(axes, DOWN, buff=1)
        self.play(Write(eq))
        self.wait(4)

from manim import *

class KNNClassificationTutorial(Scene):
    def construct(self):
        # Step 1: Dataset
        data = [
            ("2015-16", 25.3, 6.8, "SF"),
            ("2016-17", 26.4, 8.7, "SF"),
            ("2017-18", 27.5, 9.1, "PF"),
            ("2018-19", 27.4, 8.3, "SF"),
            ("2019-20", 25.3, 10.2, "PG"),
            ("2020-21", 25.0, 7.8, "PG"),
            ("2021-22", 30.3, 6.2, "C"),
            ("2022-23", 28.9, 6.8, "PF"),
            ("2023-24", 25.7, 8.3, "PF"),
            ("2024-25", 24.4, 8.2, "SF")
        ]

        colors = {"SF": BLUE, "PF": GREEN, "PG": ORANGE, "C": RED}

        # Step 2: Create Table (scaled 1.5× bigger)
        table_data = [["Season", "Points", "Assists", "Position"]] + [
            [season, f"{points:.1f}", f"{assists:.1f}", pos]
            for (season, points, assists, pos) in data
        ]

        table = Table(
            table_data,
            include_outer_lines=True,
            element_to_mobject=lambda text: Text(str(text), font_size=24),
            arrange_in_grid_config={"cell_alignment": ORIGIN},
        ).scale(0.65).to_edge(LEFT, buff=0.5)

        self.play(Create(table))
        self.wait(1)

        # Step 3: Axes
        axes = Axes(
            x_range=[24, 31, 1],
            y_range=[6, 11, 1],
            x_length=5.5,
            y_length=4.5,
            axis_config={"include_numbers": True, "font_size": 24},
        ).to_edge(RIGHT, buff=0.8)

        # Properly positioned labels
        x_label = Text("Points", font_size=28).next_to(axes.x_axis, DOWN, buff=0.25).shift(RIGHT * 0.3)
        y_label = Text("Assists", font_size=28).next_to(axes.y_axis, UP, buff=0.3)

        self.play(Create(axes), Write(x_label), Write(y_label))
        self.wait(1)

        # Step 4: Plot data points
        dots = []
        for (season, x, y, pos) in data:
            dot = Dot(axes.coords_to_point(x, y), color=colors[pos])
            label = Text(pos, font_size=20).next_to(dot, UP, buff=0.1)
            self.play(FadeIn(dot), Write(label), run_time=0.4)
            dots.append((dot, pos, (x, y)))
        self.wait(1)

        # Step 5: Test point (27, 8.5)
        test_point = (27, 8.5)
        test_dot = Dot(axes.coords_to_point(*test_point), color=YELLOW).scale(1.2)
        test_label = Text("?", font_size=28, color=YELLOW).next_to(test_dot, UP)
        self.play(FadeIn(test_dot), Write(test_label))
        self.wait(1)

        # Step 6: Draw lines to nearest SF points: (26.4, 8.7), (27.4, 8.3)
        nearest_sf_points = [(26.4, 8.7), (27.4, 8.3)]
        lines = []
        for neighbor in nearest_sf_points:
            line = DashedLine(
                axes.coords_to_point(*test_point),
                axes.coords_to_point(*neighbor),
                color=WHITE,
            )
            self.play(Create(line), run_time=0.8)
            lines.append(line)
        self.wait(1)

        # Step 7: Highlight nearest neighbors
        highlights = []
        for neighbor in nearest_sf_points:
            highlight = Circle(radius=0.15, color=YELLOW).move_to(
                axes.coords_to_point(*neighbor)
            )
            self.play(Create(highlight))
            highlights.append(highlight)
        self.wait(1)

        # Step 8: Prediction text
        prediction_text = Tex(r"Predicted Class: \textbf{SF}", color=BLUE).scale(0.8)
        prediction_text.next_to(axes, DOWN, buff=0.6)
        self.play(Write(prediction_text))

        # Step 9: Change test point color to SF
        self.play(test_dot.animate.set_color(BLUE), run_time=1.0)
        self.wait(4)

