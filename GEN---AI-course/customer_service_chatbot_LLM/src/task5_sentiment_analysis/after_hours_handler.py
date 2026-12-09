from datetime import datetime, time, timedelta


class AfterHoursHandler:

    def __init__(
        self,
        start_hour=9,
        end_hour=17,
        holidays=None,
        working_days=None
    ):

        self.start_hour = start_hour
        self.end_hour = end_hour

        self.holidays = set(holidays or [])

        self.working_days = set(
            working_days if working_days is not None
            else [0, 1, 2, 3, 4]
        )

    def is_working_day(self, date):

        return (
            date.weekday() in self.working_days
            and date.isoformat() not in self.holidays
        )

    def is_business_hours(self, current_time):

        return (
            self.is_working_day(current_time.date())
            and time(self.start_hour) <= current_time.time()
            < time(self.end_hour)
        )

    def next_working_time(self, current_time):

        next_time = current_time.replace(
            hour=self.start_hour,
            minute=0,
            second=0,
            microsecond=0
        )

        if current_time.time() >= time(self.end_hour):
            next_time += timedelta(days=1)

        while not self.is_working_day(next_time.date()):
            next_time += timedelta(days=1)

        return next_time

    def handle(self, message, urgent=False, current_time=None):

        current_time = current_time or datetime.now()

        if self.is_business_hours(current_time):

            return {
                "queue": "normal",
                "scheduled_at": current_time.isoformat(),
                "message": "Request received during business hours."
            }

        if urgent:

            return {
                "queue": "on_call",
                "scheduled_at": current_time.isoformat(),
                "message": "Urgent complaint sent to on-call support."
            }

        next_time = self.next_working_time(current_time)

        return {
            "queue": "next_working_day",
            "scheduled_at": next_time.isoformat(),
            "message": "Complaint scheduled for the next working day."
        }