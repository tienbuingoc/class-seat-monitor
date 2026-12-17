"""Manual, one-shot test of the normal DTU seat alert using a real open class."""

from copy import deepcopy
import logging

from monitor_once import setup_logging
from src.monitor import SeatMonitor


def main():
    setup_logging()
    logger = logging.getLogger(__name__)
    monitor = SeatMonitor("config.yaml")

    # Temporarily remove class filters in memory; never edit config.yaml.
    courses_config = deepcopy(monitor.scraper.config["courses_to_monitor"])
    original_codes = set()
    for course_config in courses_config:
        original_codes.update(course_config.get("class_codes", []))
        course_config.pop("class_codes", None)
    monitor.scraper.config["courses_to_monitor"] = courses_config

    courses = monitor.scraper.scrape_courses()
    candidates = [
        course for course in courses
        if course.available_seats > 0
        and course.registration_code not in original_codes
    ]
    if not candidates:
        logger.error("No other open class found for a real seat alert test.")
        return 1

    # Choose one alternative class with the most available seats.
    selected = max(candidates, key=lambda course: course.available_seats)
    data = selected.to_dict()
    data["course_name"] = "[TEST - KHONG CAN DANG KY] " + data["course_name"]
    logger.info(
        "Testing exactly one open class: %s (%s), %s available seats",
        selected.class_name, selected.registration_code, selected.available_seats,
    )

    if not monitor._process_course(data, monitor.db.get_monitored_courses()):
        logger.error("Test alert was not sent. Check Telegram and database logs.")
        return 1

    logger.info("One real seat alert test sent successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
