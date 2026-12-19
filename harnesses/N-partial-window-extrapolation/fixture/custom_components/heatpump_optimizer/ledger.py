MIN_COVERAGE_HOURS = 24.0


def scale(month_hours, settled_hours):
    if settled_hours < MIN_COVERAGE_HOURS:
        return None
    return month_hours / settled_hours
