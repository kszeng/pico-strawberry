from time import localtime, time


MONTH_NAMES = [
    '', 'January', 'February', 'March', 'April', 'May', 'June',
    'July', 'August', 'September', 'October', 'November', 'December'
]

WEEKDAY_NAMES = [
    'Sunday', 'Monday', 'Tuesday', 'Wednesday',
    'Thursday', 'Friday', 'Saturday'
]

class Instant:
    local = None


    def __init__(self, timestamp=None, offset=0):
        if timestamp:
            self.timestamp = timestamp
        else:
            self.timestamp = time()
        self.offset = offset


    def _check_local(self):
        if self.local is None:
            self.local = localtime(self.timestamp + self.offset*3600)
        return self.local


    def hour24(self):
        return self._check_local()[3]


    def hour(self):
        h = self.hour24() % 12
        return h if h != 0 else 12


    def meridiem(self):
        return 'am' if self.hour24() < 12 else 'pm'


    def hourMinute(self):
        return f'{self.hour()}:{self.minute():02d}'


    def hourMinuteLong(self):
        return self.hourMinute() + ' ' + self.meridiem()


    def hourShort(self):
        return f'{self.hour()}{self.meridiem()[0]}'


    def minute(self):
        return self._check_local()[4]


    def day(self):
       return self._check_local()[2]


    def month(self):
        return self._check_local()[1]


    def monthLetter(self):
        return self.monthName()[0]


    def monthName(self):
        return MONTH_NAMES[self.month()]


    def monthNameShort(self):
        return self.monthName()[:3]


    def year(self):
       return self._check_local()[0]


    def weekday(self):
        # changes to JS-style indices (Sunday is 0)
        # rather than UNIX-style (Monday is 0)
        return (self._check_local()[6] + 1) % 7


    def weekdayLetter(self):
        return self.weekdayName()[0]


    def weekdayName(self):
        return WEEKDAY_NAMES[self.weekday()]


    def weekdayNameShort(self):
        return self.weekdayName()[:3]
