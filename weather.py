from sketch import Sketch
from instant import Instant


def requestWeather(lat, lon):
    Sketch.connect_wifi()
    Sketch.init_time()
    return Weather(lat, lon)


class Weather:
    ready = False
    units = 'imperial'

    def __init__(self, lat, lon):
        self.data = Sketch.loadJSON(self._url_for(lat, lon))
        self.ready = True


    @staticmethod
    def _url_for(lat, lon):
        return f'https://weather.fathom.info/minicast/{lat},{lon}'


    def _instantFrom(self, value):
        return Instant(value, self.data['timeZoneOffset'])


    def getTime(self, range=None):
        if range:
            return [ self._instantFrom(x) for x in self.data[range]['forecastStart'] ]
        else:
            return self._instantFrom(self.data['current']['asOf'])


    def nearestOffset(self, range):
        times = self.getTime(range)
        now = Instant(None, self.data['timeZoneOffset'])
        if range == 'hours':
            for i in range(len(times)):
                # print(f'checking {times[i].timestamp} against {now.timestamp}')
                if times[i].timestamp > now.timestamp:
                    # print(f'nearest is {times[i-1].timestamp} which has hour {times[i-1].hour24()}')
                    return i - 1

        elif range == 'days':
            for i in range(len(times)):
                if times[i].day() == now.day():
                    return i


    # CONDITIONS

    def getConditionCode(self, range='current'):
        return self.data[range]['conditionCode']


    def getConditionText(self, range=None):
        if range:
            return [ self._conditionCodeToText(x) for x in self.getConditionCode(range) ]
        else:
            return self._conditionCodeToText(self.getConditionCode())


    # TEMPERATURE

    def getTemperature(self, range=None):
        if range:
            return [ self._convertCelsius(x) for x in self.data[range]['temperature'] ]
        else:
            return self._convertCelsius(self.data['current']['temperature'])


    def getTemperatureMin(self, range=None):
        if range == 'days':
            return [ self._convertCelsius(x) for x in self.data[range]['temperatureMin'] ]


    def getTemperatureMax(self, range=None):
        if range == 'days':
            return [ self._convertCelsius(x) for x in self.data[range]['temperatureMax'] ]


    def getApparentTemperature(self, range='current'):
        if range == 'hours':
            return [ self._convertCelsius(x) for x in self.data[range]['temperatureApparent'] ]
        elif range == 'current':
            return self._convertCelsius(self.data[range]['temperatureApparent'])


    # PRECIPITATION

    def getPrecipitationChance(self, range):
        return self.data[range]['precipitationChance']


    def getPrecipitationAmount(self, range='current'):
        if range == 'days' or range == 'hours':
            return [ self._convertCentimeters(x) for x in self.data[range]['precipitationAmount'] ]
        elif range == 'current':
            return self._convertCentimeters(self.data[range]['precipitationAmount'])


    def getPrecipitationIntensity(self, range='current'):
        if range == 'hours' or range == 'minutes':
            return [ self._convertMillimeters(x) for x in self.data[range]['precipitationIntensity'] ]
        elif range == 'current':
            return self._convertMillimeters(self.data[range]['precipitationIntensity'])


    def getPrecipitationType(self, range):
        if range == 'days' or range == 'hours':
            return self.data[range]['precipitationType']


    # WIND

    def getWindSpeed(self, range='current'):
        if range == 'hours':
            return [ self._convertKilometers(x) for x in self.data[range]['windSpeed'] ]
        elif range == 'current':
            return self._convertKilometers(self.data[range]['windSpeed'])


    def getWindDirection(self, range='current'):
        return self.data[range]['windDirection']


    def getWindGust(self, range):
        return self.data[range]['windGust']


    # OTHER

    def getHumidity(self, range='current'):
        return self.data[range]['humidity']


    def getCloudCover(self, range='current'):
        return self.data[range]['cloudCover']


    def getMoonPhase(self, range='current'):
        return self.data[range]['moonPhase']


    def getLatitude(self):
        return self.data['latitude']


    def getLongitude(self):
        return self.data['longitude']


    def setUnits(self, newUnits):
        if newUnits == 'metric' or newUnits == 'imperial':
            self.units = newUnits;


    def getData(self):
        return self.data


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .


    def _convertCelsius(self, what):
        if isinstance(what, list):
            return [ self._convertCelsius(x) for x in what ]
        else:
            return what if self.units == 'metric' else (what * 1.8 + 32)


    def _convertKilometers(self, what):
        if isinstance(what, list):
            return [ self._convertKilometers(x) for x in what ]
        else:
            return what if self.units == 'metric' else (what / 1.609344)


    def _convertMillimeters(self, what):
        if isinstance(what, list):
            return [ self._convertMillimeters(x) for x in what ]
        else:
            return what if self.units == 'metric' else (what / 25.4)


    def _convertCentimeters(self, what):
        if isinstance(what, list):
            return [ self._convertMillimeters(x) for x in what ]
        else:
            return what if self.units == 'metric' else (what / 2.54)


    @staticmethod
    def _conditionCodeToText(cond):
        import re
        # findall() not available in MicroPython
        # return ' '.join(re.findall(r'[A-Z][^A-Z]*', code.replace('And', ' &')))
        cond = cond.replace('And', ' &')
        return ' '.join(re.sub(r'([A-Z])', r' \1', cond).split())
