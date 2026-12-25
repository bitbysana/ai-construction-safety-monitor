def contains(region, box):
    left, top, right, bottom = region
    x = (box[0] + box[2]) / 2
    y = (box[1] + box[3]) / 2
    return left <= x <= right and top <= y <= bottom


def area(box):
    return (box[2] - box[0]) * (box[3] - box[1])


def overlap(first, second):
    width = min(first[2], second[2]) - max(first[0], second[0])
    height = min(first[3], second[3]) - max(first[1], second[1])

    if width <= 0 or height <= 0:
        return 0

    shared = width * height
    return shared / (area(first) + area(second) - shared)
