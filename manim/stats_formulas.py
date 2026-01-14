from manim import *

# Shared animation style
class StatsBase(Scene):
    def title_and_formula(self, title_text, formula_tex, colors_map):
        # Title
        title = Text(title_text, font_size=36).to_edge(UP)
        formula = MathTex(formula_tex, font_size=72)
        formula.set_color_by_tex_to_color_map(colors_map)
        formula.move_to(ORIGIN)

        self.play(Write(title))
        self.wait(0.5)
        self.play(Write(formula))
        self.wait(1.5)
        self.play(FadeOut(title), FadeOut(formula))
        self.wait(0.3)




from manim import *

class MeanFormula(Scene):
    def construct(self):
        # Step 1: Title
        title = Text("Calculating the Mean", font_size=36).to_edge(UP)
        self.play(Write(title))
        self.wait(0.5)

        # Step 2: Display the numbers
        numbers = [24.4, 25.0, 25.7, 28.9, 30.3]
        num_texts = [MathTex(str(n), font_size=36) for n in numbers]
        VGroup(*num_texts).arrange(RIGHT, buff=0.8).move_to(UP * 1.5)
        self.play(*[FadeIn(t, shift=DOWN) for t in num_texts])
        self.wait(1)

        # Step 3: Fade in plus signs between numbers
        plus_signs = [MathTex("+", font_size=36) for _ in range(len(numbers) - 1)]
        for i, plus in enumerate(plus_signs):
            plus.next_to(num_texts[i], RIGHT, buff=0.2)
        self.play(*[FadeIn(p) for p in plus_signs])
        self.wait(0.5)

        # Step 4: Show the summation expression below
        sum_expr = MathTex("24.4 + 25.0 + 25.7 + 28.9 + 30.3", font_size=36)
        sum_expr.next_to(VGroup(*num_texts), DOWN, buff=0.8)
        self.play(Write(sum_expr))
        self.wait(0.5)

        # Step 5: Show equals and total (centered)
        total_expr = MathTex("= 134.3", font_size=36)
        total_expr.next_to(sum_expr, RIGHT, buff=0.3)
        group = VGroup(sum_expr, total_expr)
        group.move_to(ORIGIN)  # Center the entire expression
        self.play(Write(total_expr))
        self.wait(1)

        # Step 6: Divide by 5 (centered)
        divide_expr = MathTex(r"\frac{134.3}{5} = 26.86", font_size=48)
        divide_expr.move_to(ORIGIN)
        self.play(ReplacementTransform(group, divide_expr))
        self.wait(1)

        # Step 7: Final mean result (centered)
        final_result = Text("Mean = 26.86", font_size=48, color=YELLOW)
        final_result.next_to(divide_expr, DOWN, buff=0.8)
        final_result.move_to(DOWN * 1.5)
        self.play(FadeIn(final_result, shift=UP))
        self.wait(2)



class MedianFormula(Scene):
    def construct(self):
        # Step 1: Title
        title = Text("Calculating the Median", font_size=36).to_edge(UP)
        self.play(Write(title))
        self.wait(0.5)

        # Step 2: Unsorted numbers
        unsorted_numbers = [25.0, 30.3, 28.9, 25.7, 24.4]
        unsorted_texts = [MathTex(str(n), font_size=36) for n in unsorted_numbers]
        unsorted_group = VGroup(*unsorted_texts).arrange(RIGHT, buff=1.0).move_to(UP * 0.5)
        unsorted_label = Text("Unsorted Data", font_size=28).next_to(unsorted_group, UP)
        self.play(FadeIn(unsorted_label, shift=UP))
        self.play(*[FadeIn(n, shift=DOWN) for n in unsorted_texts])
        self.wait(1.0)

        # Step 3: Sorting animation
        sorted_numbers = sorted(unsorted_numbers)
        sorted_texts = [MathTex(str(n), font_size=36) for n in sorted_numbers]
        sorted_group = VGroup(*sorted_texts).arrange(RIGHT, buff=1.0).move_to(UP * 0.5)

        arrow = MathTex(r"\Downarrow", font_size=48).next_to(unsorted_group, DOWN, buff=0.8)
        sorting_label = Text("Sort the data", font_size=28).next_to(arrow, DOWN)
        self.play(Write(arrow), FadeIn(sorting_label))
        self.wait(0.8)

        self.play(
            *[Transform(unsorted_texts[i], sorted_texts[i]) for i in range(len(unsorted_texts))],
            FadeOut(arrow),
            FadeOut(sorting_label),
            FadeOut(unsorted_label)
        )
        self.wait(0.8)

        ordered_label = Text("Ordered Data", font_size=28).next_to(sorted_group, UP)
        self.play(FadeIn(ordered_label, shift=UP))
        self.wait(0.5)

        # Step 4: Highlight the middle value
        median_index = len(sorted_numbers) // 2
        median_value = unsorted_texts[median_index]  # these have been transformed to sorted positions

        highlight_box = SurroundingRectangle(median_value, color=YELLOW, buff=0.2)
        self.play(Create(highlight_box))
        self.wait(0.5)

        explain = Text("Middle value (Median) = 25.7", font_size=32, color=YELLOW)
        explain.next_to(sorted_group, DOWN, buff=1.0)
        self.play(Write(explain))
        self.wait(1.5)

        # Step 5: Transition to centered result
        final_result = Text("Median = 25.7", font_size=48, color=YELLOW)
        final_result.move_to(DOWN * 0.5)
        self.play(
            FadeOut(VGroup(sorted_group, ordered_label, highlight_box, explain)),
            FadeIn(final_result, shift=UP)
        )
        self.wait(2)


class ModeFormula(Scene):
    def construct(self):
        # Step 1: Title
        title = Text("Calculating the Mode", font_size=36).to_edge(UP)
        self.play(Write(title))
        self.wait(0.5)

        # Step 2: Data points
        numbers = [24, 25, 25, 28, 30]
        number_texts = [MathTex(str(n), font_size=36) for n in numbers]
        number_group = VGroup(*number_texts).arrange(RIGHT, buff=1.0).move_to(UP * 0.5)
        label = Text("Data Set", font_size=28).next_to(number_group, UP)
        self.play(FadeIn(label, shift=UP))
        self.play(*[FadeIn(n, shift=DOWN) for n in number_texts])
        self.wait(1)

        # Step 3: Highlight duplicates
        self.play(
            number_texts[1].animate.set_color(YELLOW),
            number_texts[2].animate.set_color(YELLOW)
        )
        highlight_box_1 = SurroundingRectangle(number_texts[1], color=YELLOW, buff=0.2)
        highlight_box_2 = SurroundingRectangle(number_texts[2], color=YELLOW, buff=0.2)
        self.play(Create(highlight_box_1), Create(highlight_box_2))
        self.wait(0.8)

        # Step 4: Show explanation
        explain = Text("25 appears most frequently → Mode = 25", font_size=32, color=YELLOW)
        explain.next_to(number_group, DOWN, buff=1.0)
        self.play(Write(explain))
        self.wait(1.5)

        # Step 5: Transition to final centered result
        final_result = Text("Mode = 25", font_size=48, color=YELLOW)
        final_result.move_to(DOWN * 0.5)
        self.play(
            FadeOut(VGroup(number_group, label, highlight_box_1, highlight_box_2, explain)),
            FadeIn(final_result, shift=UP)
        )
        self.wait(2)