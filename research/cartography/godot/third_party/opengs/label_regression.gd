extends RefCounted
# Adapted OpenGS map/country_label.gd at 8cf999c27912b22ca629811b6811e714ec7f1f99.
# Copyright (c) 2025 Thomas-Holtvedt. MIT; see LICENSE.
# Replace Province inputs with screen-space Vector2; guard degenerate vertical samples.
static func calculate_linear_regression(points: Array) -> Vector2:
    var n: int = points.size()
    var sum_x: float = 0.0
    var sum_y: float = 0.0
    var sum_xy: float = 0.0
    var sum_x_squared: float = 0.0

    for point: Vector2 in points:
        var x: float = point.x
        var y: float = point.y
        sum_x += x
        sum_y += y
        sum_xy += x * y
        sum_x_squared += x * x

    var denominator: float = n * sum_x_squared - sum_x * sum_x
    if n < 2 or absf(denominator) < 0.000001:
        return Vector2(sum_y / max(1,n),0.0)
    var slope: float = (n * sum_xy - sum_x * sum_y) / denominator
    var intercept: float = (sum_y - slope * sum_x) / n
    return Vector2(intercept, slope)



# Use the regression slope only for restrained country lettering; no curved text dependency.
static func readable_angle(points: Array) -> float:
    if points.size() < 2: return 0.0
    return clampf(atan(calculate_linear_regression(points).y),-0.18,0.18)
