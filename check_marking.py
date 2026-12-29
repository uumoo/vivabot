"""
How well does the no-AI marking work? Compares it with the expected marks for made-up answers.

    python check_marking.py

Each question has a right answer in other words, a half answer and a wrong one.
"""
from pathlib import Path

import vivabot as v

CASES = {
    "What is a digital image?": ["It is a grid of pixels where every pixel holds a number for how bright it is",
        "It is made of small pixels", "It is a photograph printed on paper"],
    "What is a histogram?": ["A chart counting the pixels at each brightness level",
        "Some kind of chart", "A filter that removes noise"],
    "What is a mean filter?": ["It smooths the picture by replacing every pixel with the average of the pixels around it",
        "It smooths the image", "It finds the borders of objects"],
    "What is the median filter used for?": ["Removing salt and pepper noise without blurring edges much",
        "It gets rid of noise", "Making the image brighter"],
    "Why? The median filter handles extreme values well.": ["Outliers do not pull the middle value when you sort the list",
        "It uses the middle value", "Because it takes the average of all values"],
    "What is an edge?": ["A location where brightness changes suddenly in the picture",
        "Where something changes", "The centre of an object"],
    "What is the Sobel operator used for?": ["It estimates the brightness gradient in the horizontal and vertical directions",
        "It computes a gradient", "It is used to fill holes in objects"],
    "Name the four main steps of the Canny detector.": [
        "Gaussian smoothing, computing the gradient, non-maximum suppression, then hysteresis thresholding",
        "Smoothing, gradient and thresholding", "Erosion, dilation, opening and closing"],
    "What is segmentation?": ["Splitting a picture into regions or objects that mean something",
        "It splits up the picture", "Compressing a file to save space"],
    "What is thresholding?": ["Each pixel is compared with a chosen value to separate objects from the background",
        "It compares every pixel with something", "It rotates and scales the image"],
    "What is Otsu's method?": ["It picks the threshold automatically so that the variance within the two classes is as small as possible",
        "It chooses a threshold", "It sharpens edges with a second derivative"],
    "What is dilation?": ["It makes bright objects bigger and closes small holes",
        "Bright things expand", "It turns a colour picture into gray"],
}


def run(show=True):
    pages = v.tidy(v.read_pages(Path(__file__).with_name("sample_notes.pdf").read_bytes(), "pdf"))
    items = {i["question"].lower(): i for i in v.make_questions(pages)}
    table = {k: {"good": 0, "partly": 0, "not yet": 0} for k in ("good", "partly", "not yet")}
    for question, answers in CASES.items():
        item = items[question.lower()]
        for label, answer in zip(table, answers):
            r = v.mark_by_words(item, answer)
            table[label][r["verdict"]] += 1
            if show and r["verdict"] != label:
                print(f"{label:8} marked {r['verdict']:8} {r['score']:.0%}  {question}  <- {answer}")
    if show:
        for label, row in table.items():
            print(f"Labelled {label:8}", row)
        print("Agreement:", sum(table[k][k] for k in table), "of", sum(sum(r.values()) for r in table.values()))
    return table


if __name__ == "__main__":
    run()
