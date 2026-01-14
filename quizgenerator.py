import random
import numpy as np
from statistics import mean, median, mode

def generate_numeric_list(n=7):
    return [random.randint(1, 50) for _ in range(n)]

def generate_mean_question():
    nums = generate_numeric_list()
    correct = round(mean(nums), 2)
    q = f"What is the mean of the numbers: {nums} ?"
    return q, correct

def generate_median_question():
    nums = generate_numeric_list()
    correct = median(nums)
    q = f"What is the median of the numbers: {nums} ?"
    return q, correct

def generate_mode_question():
    nums = generate_numeric_list()
    nums[random.randint(0, 5)] = nums[0]  # force a mode
    correct = mode(nums)
    q = f"What is the mode of the numbers: {nums} ?"
    return q, correct

def generate_bar_graph_question():
    categories = ["A", "B", "C", "D"]
    values = [random.randint(1, 20) for _ in categories]

    max_cat = categories[values.index(max(values))]
    
    q = f"Given the bar graph counts {dict(zip(categories, values))}, which category has the highest count?"
    return q, max_cat

def generate_pie_chart_question():
    categories = ["Apple", "Banana", "Grape", "Mango"]
    values = [random.randint(10, 50) for _ in categories]

    max_cat = categories[values.index(max(values))]
    
    q = f"In the pie chart of proportions {dict(zip(categories, values))}, which category has the highest proportion?"
    return q, max_cat

def generate_scatter_question():
    corr = random.choice(["positive", "negative"])

    # generate correlated data
    x = list(range(1, 8))
    if corr == "positive":
        y = [v + random.randint(0, 3) for v in x]
    else:
        y = [20 - v + random.randint(0, 3) for v in x]

    q = f"Given the scatter points X={x}, Y={y}, does the data show positive or negative correlation?"
    return q, corr

def generate_line_question():
    direction = random.choice(["increasing", "decreasing"])
    points = []

    val = random.randint(5, 15)
    for i in range(6):
        val += random.randint(1, 4) if direction == "increasing" else -random.randint(1, 4)
        points.append(val)

    q = f"Given the line graph values {points}, is the trend increasing or decreasing?"
    return q, direction

def generate_regression_question():
    slope = round(random.uniform(0.5, 2.5), 2)
    intercept = random.randint(1, 10)

    x = 10
    y = round(slope * x + intercept, 2)

    q = f"If the regression line is y = {round(slope,2)}x + {intercept}, what is the predicted value at x = 10?"
    return q, y

def generate_classification_question():
    classes = ["A", "B"]
    dataset = [(random.randint(1, 10), random.randint(1, 10), random.choice(classes)) for _ in range(6)]
    test_point = (5,5)

    # compute distances
    distances = sorted(dataset, key=lambda p: (p[0]-5)**2 + (p[1]-5)**2)
    nearest = distances[:2]

    labels = [p[2] for p in nearest]
    prediction = max(set(labels), key=labels.count)

    q = f"Dataset: {dataset}. Using KNN (k=2), predict the class for test point {test_point}."
    return q, prediction

QUESTION_TYPES = {
    "Mean": generate_mean_question,
    "Median": generate_median_question,
    "Mode": generate_mode_question,
    "Bar Graph": generate_bar_graph_question,
    "Pie Chart": generate_pie_chart_question,
    "Scatter Plot": generate_scatter_question,
    "Line Graph": generate_line_question,
    "Regression": generate_regression_question,
    "Classification": generate_classification_question
}
