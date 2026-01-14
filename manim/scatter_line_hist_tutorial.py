from manim import *
import numpy as np

class ScatterPlotTutorial(Scene):
    def construct(self):
        # Data
        seasons = ["2015-16","2016-17","2017-18","2018-19","2019-20",
                   "2020-21","2021-22","2022-23","2023-24","2024-25"]
        attempted = np.array([14.9,13.5,14.3,14.0,13.1,12.0,13.8,15.3,12.8,12.5])
        scored = np.array([8.6,8.3,8.6,8.1,7.4,7.1,8.6,8.9,7.5,7.2])

        # Table (left side)
        table_data = [["2PA", "2PS"]] + [[str(a), str(s)] for a, s in zip(attempted, scored)]
        table = Table(table_data, include_outer_lines=True, h_buff=1.0)
        table.scale(0.5).to_edge(LEFT)
        self.play(Create(table))
        self.wait(0.5)

        # Axes (re-centered, shortened x-axis)
        axes = Axes(
            x_range=[11, 16, 1],
            y_range=[6.5, 9.5, 0.5],
            axis_config={"include_numbers": True, "font_size": 28},
            tips=False
        )
        axes.scale(0.8).shift(RIGHT * 1.75)  # re-centered slightly left
        x_label = axes.get_x_axis_label("2 Pointers Attempted")
        # Move y-label above the axis
        y_label = Text("2 Pointers Scored", font_size=28).next_to(axes.y_axis, UP, buff=0.2).shift(RIGHT * 0.4)

        self.play(Create(axes), Write(x_label), Write(y_label))
        self.wait(0.5)

        # Plot points
        points = [axes.coords_to_point(x, y) for x, y in zip(attempted, scored)]
        dots = [Dot(p, color=YELLOW) for p in points]
        labels = [Text(seasons[i], font_size=20).next_to(dots[i], UP, buff=0.1) for i in range(len(dots))]

        for i, dot in enumerate(dots):
            # Highlight corresponding table row
            highlight = table.get_rows()[i+1].copy().set_color(YELLOW)
            self.play(ReplacementTransform(table.get_rows()[i+1].copy(), highlight), FadeIn(dot), run_time=0.6)
            self.play(Write(labels[i]), run_time=0.4)
            self.wait(0.2)
            highlight.set_color(WHITE)

        self.wait(1)

        # Regression line
        coeffs = np.polyfit(attempted, scored, 1)
        poly = np.poly1d(coeffs)
        x_vals = np.linspace(11, 15, 100)
        y_vals = poly(x_vals)
        line_points = [axes.coords_to_point(x, y) for x, y in zip(x_vals, y_vals)]
        regression_line = VMobject(color=BLUE).set_points_smoothly(line_points)

        self.play(Create(regression_line), run_time=2)
        self.wait(4)




class LineGraphTutorial(Scene):
    def construct(self):
        # Original data
        seasons = ["2015-16","2016-17","2017-18","2018-19","2019-20",
                   "2020-21","2021-22","2022-23","2023-24","2024-25"]
        attempted = np.array([14.9,13.5,14.3,14.0,13.1,12.0,13.8,15.3,12.8,12.5])
        scored = np.array([8.6,8.3,8.6,8.1,7.4,7.1,8.6,8.9,7.5,7.2])

        # Sort data by 'attempted' (x-axis)
        sort_idx = np.argsort(attempted)
        attempted = attempted[sort_idx]
        scored = scored[sort_idx]
        seasons = [seasons[i] for i in sort_idx]

        # Table (left side)
        table_data = [["2PA", "2PS"]] + [[str(a), str(s)] for a, s in zip(attempted, scored)]
        table = Table(table_data, include_outer_lines=True, h_buff=1.0)
        table.scale(0.5).to_edge(LEFT)
        self.play(Create(table))
        self.wait(0.5)

        # Axes (re-centered, same layout as scatter)
        axes = Axes(
            x_range=[11, 16, 1],
            y_range=[6.5, 9.5, 0.5],
            axis_config={"include_numbers": True, "font_size": 28},
            tips=False
        )
        axes.scale(0.8).shift(RIGHT * 1.75)
        x_label = axes.get_x_axis_label("2 Pointers Attempted")
        y_label = Text("2 Pointers Scored", font_size=28).next_to(axes.y_axis, UP, buff=0.2).shift(RIGHT * 0.4)

        self.play(Create(axes), Write(x_label), Write(y_label))
        self.wait(0.5)

        # Points (sorted)
        points = [axes.coords_to_point(x, y) for x, y in zip(attempted, scored)]
        dots = [Dot(p, color=YELLOW) for p in points]

        # Progressive line setup
        line = VMobject(color=BLUE)
        line.set_points_as_corners([points[0]])

        # Animate progressively
        self.play(FadeIn(dots[0]))
        for i in range(1, len(points)):
            highlight = table.get_rows()[i+1].copy().set_color(YELLOW)
            segment = [points[i-1], points[i]]
            new_line = VMobject(color=BLUE).set_points_as_corners(segment)

            # Highlight + point
            self.play(ReplacementTransform(table.get_rows()[i+1].copy(), highlight),
                      FadeIn(dots[i]), run_time=0.6)

            # Draw connecting segment
            self.play(Create(new_line), run_time=0.6)
            line.append_points(new_line.points)
            self.wait(0.2)

            highlight.set_color(WHITE)

        self.wait(4)

from manim import *
import numpy as np

class TimeSeriesTutorial(Scene):
    def construct(self):
        # Data
        seasons = ["2015-16","2016-17","2017-18","2018-19","2019-20",
                   "2020-21","2021-22","2022-23","2023-24","2024-25"]
        scored = np.array([8.6,8.3,8.6,8.1,7.4,7.1,8.6,8.9,7.5,7.2])

        # Table (left)
        table_data = [["Season", "2PS"]] + [[s, str(p)] for s, p in zip(seasons, scored)]
        table = Table(table_data, include_outer_lines=True, h_buff=1.0)
        table.scale(0.5).to_edge(LEFT)
        self.play(Create(table))
        self.wait(0.5)

        # Numeric x positions for each season
        x_vals = np.arange(len(seasons))
        y_vals = scored

        # Axes — no x numbers, only y-ticks
        axes = Axes(
            x_range=[-0.5, len(seasons) - 0.5, 1],
            y_range=[6.5, 9.5, 0.5],
            x_axis_config={"include_numbers": False},
            y_axis_config={"include_numbers": True, "font_size": 28},
            tips=False
        )
        axes.scale(0.8).shift(RIGHT * 1.75 + UP * 0.5)  # shift entire graph upward

        # Labels
        x_label = Text("Season", font_size=28).next_to(axes.x_axis, DOWN, buff=1.3)
        y_label = Text("2 Pointers Scored", font_size=28).next_to(axes.y_axis, UP, buff=0.2).shift(RIGHT * 0.5)

        # Season labels (x-ticks), rotated 90° anticlockwise
        x_ticks = [
            Text(s, font_size=22).rotate(90 * DEGREES).next_to(axes.c2p(i, 6.4), DOWN, buff=0.1)
            for i, s in enumerate(seasons)
        ]

        # Draw axes
        self.play(Create(axes), Write(y_label))
        for label in x_ticks:
            self.play(Write(label), run_time=0.1)
        self.wait(0.5)
        self.play(Write(x_label))

        # Points
        points = [axes.c2p(x, y) for x, y in zip(x_vals, y_vals)]
        dots = [Dot(p, color=YELLOW) for p in points]

        # Line setup
        line = VMobject(color=BLUE)
        line.set_points_as_corners([points[0]])

        # Animate progressively
        self.play(FadeIn(dots[0]))
        for i in range(1, len(points)):
            highlight = table.get_rows()[i+1].copy().set_color(YELLOW)
            segment = [points[i-1], points[i]]
            new_line = VMobject(color=BLUE).set_points_as_corners(segment)

            # Highlight + point
            self.play(ReplacementTransform(table.get_rows()[i+1].copy(), highlight),
                      FadeIn(dots[i]), run_time=0.6)

            # Draw connecting line segment
            self.play(Create(new_line), run_time=0.6)
            line.append_points(new_line.points)
            self.wait(0.2)

            highlight.set_color(WHITE)

        self.wait(4)


from manim import *
import numpy as np

class HistogramTutorial(Scene):
    def construct(self):
        # === Data ===
        seasons = ["2015-16","2016-17","2017-18","2018-19","2019-20",
                   "2020-21","2021-22","2022-23","2023-24","2024-25"]
        two_ps = np.array([8.6,8.3,8.6,8.1,7.4,7.1,8.6,8.9,7.5,7.2])

        # === Table ===
        table_data = [["Season", "2PS"]] + [[s, str(p)] for s, p in zip(seasons, two_ps)]
        table = Table(table_data, include_outer_lines=True, h_buff=1.0)
        table.scale(0.5).to_edge(LEFT)
        self.play(Create(table))
        self.wait(0.5)

        # === Histogram setup ===
        bins = np.arange(7.0, 9.5, 0.5)
        hist, edges = np.histogram(two_ps, bins=bins)

        # === Axes (1.5× larger) ===
        axes = Axes(
            x_range=[7.0, 9.5, 0.5],
            y_range=[0, max(hist) + 1, 1],
            x_length=7.5,  # ← was 5
            y_length=4.5,  # ← was 3
            axis_config={"include_numbers": True, "font_size": 28},
            tips=False
        )
        axes.shift(RIGHT * 2.5)  # keep spacing consistent with table

        # Axis labels
        x_label = Text("2 Pointers Scored", font_size=28).next_to(axes.x_axis, DOWN, buff=0.5)
        y_label = Text("Frequency", font_size=28).next_to(axes.y_axis, UP, buff=0.3).shift(RIGHT * 0.3)

        self.play(Create(axes), Write(x_label), Write(y_label))
        self.wait(0.5)

        # === Bars ===
        bars = []
        for left, right in zip(edges[:-1], edges[1:]):
            width = right - left
            bar_center_x = (left + right) / 2
            bar = Rectangle(
                width=axes.x_axis.unit_size * width,
                height=0.001,
                fill_color=BLUE,
                fill_opacity=0.7,
                stroke_color=WHITE
            )
            bar.move_to(axes.c2p(bar_center_x, 0), DOWN)
            bars.append(bar)
            self.add(bar)

        self.wait(0.5)

        # === Animate bar growth ===
        hist_counts = np.zeros_like(hist)
        for i, value in enumerate(two_ps):
            bin_index = np.digitize(value, edges) - 1
            if bin_index >= len(hist):
                bin_index = len(hist) - 1
            hist_counts[bin_index] += 1

            highlight = table.get_rows()[i + 1].copy().set_color(YELLOW)
            self.play(ReplacementTransform(table.get_rows()[i + 1].copy(), highlight), run_time=0.4)

            left, right = edges[bin_index], edges[bin_index + 1]
            bar_center_x = (left + right) / 2
            bar_height = hist_counts[bin_index]
            bar = bars[bin_index]

            self.play(
                bar.animate.stretch_to_fit_height(bar_height * axes.y_axis.unit_size)
                    .move_to(axes.c2p(bar_center_x, bar_height / 2)),
                run_time=0.6
            )
            highlight.set_color(WHITE)
            self.wait(0.2)

        # === Numeric labels ===
        for i, bar in enumerate(bars):
            count = hist_counts[i]
            if count > 0:
                label = Text(str(count), font_size=24).next_to(bar, UP, buff=0.1)
                self.play(Write(label), run_time=0.3)

        self.wait(4)
