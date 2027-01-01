import requests
from state import LLmstate


#Defining weather extraction

def extract_weather(state:LLmstate) ->LLmstate:
    location = state['city']
    url = f"https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/{location}"

    result = requests.get(url)
    data= result.json()
    currentCondition = []
    day_info = {}
    for key, values in data.items():
        if key in ("latitude", "longitude", "address", "timezone","currentConditions"):
            day_info[key]= values    
        if key =="days":
            for i in values:
                new_dict = {}
                for day_key, day_value in i.items():
                    if day_key in ("datetime", "tempmax", "tempmin", "temp", "humidity", "windspeed", "pressure", "visibility", "conditions"):
                        new_dict[day_key]= day_value
                currentCondition.append(new_dict)
    currentCondition.append(day_info)
    state['temp'] = currentCondition
    return state