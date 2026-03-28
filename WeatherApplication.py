# Leonardo Gutierrez Munoz
# 03/23/2026 - 03/28/2026
# Weather Application Backend Project for PM Accelerator Internship
# Provides the user a basic menu that allows them to collect weather data on specific locations and store the data in a database which then have its data exported.

# All neccesary imports are made, the script will not run without these.
# SQLite was selected to make testing and debugging easier, but this would work fine with standard SQL as well.

import csv
import json
import sqlite3
import requests

# Constants are defined for readability.

ZIPCODE = 1
CITY = 2
GPSCOORDINATES = 3
VIEW = 4
UPDATE = 5
DELETE = 6
EXPORT = 7
COMPLETERESET = 8

WEATHERAPIKEY = "e8f6d1205e8e61316423da0192c62ab1"

BASEURL = "http://api.openweathermap.org/data/2.5/weather?"

# The SQL database is connected to and these 2 variables will be used throughout the program.

connection = sqlite3.connect('weather.db')
cursor = connection.cursor()

cursor.execute(" CREATE TABLE IF NOT EXISTS weatherHistory (id INTEGER PRIMARY KEY AUTOINCREMENT, country TEXT, cityName TEXT, temp REAL, humidity INTEGER, seaLevel REAL, windSpeed REAL, requestDateAndTime DATETIME DEFAULT CURRENT_TIMESTAMP) ")

# Basic Variables are Defined. Main did this due to Force of habit from languages like Java and C++.

# General Variables used for collecting API Data.

userChoice = 0

inputInfo = ""

inputInfo2 = ""

completeURL = ""

apiData = None

# A API helper function is defined and will be used several times throughout the script.

# Data from the API connection is stored in a database in the following function. Its simple but very important.

def apiConnect(completeURL):
    try:
        response = requests.get(completeURL)
        if (response.status_code == 200):
            return response.json()
        else:
            print("Error 404, Please Try Again.")
            return None
    except Exception as apiError:
        print(apiError)

# Helper function takes the apiData, splits it apart and assigns certain data to variables. This data is then added to the SQL database.

def databaseAddition(apiData):

    # Various Variables used to hold hold individual data values from apiData.

    databaseData = {}

    country = apiData['sys']['country'] 

    cityName = apiData['name'] 

    temperature = apiData['main']['temp'] 

    humidity = apiData['main']['humidity'] 

    pressure = apiData['main']['pressure']

    windSpeed = apiData['wind']['speed']

    date = None

    # Using parameterized queries the variables are stored into the SQL table. The inputs are treated like data instead of commands prevent SQL injection. I won't lie this is pretty long.

    cursor.execute("INSERT INTO weatherHistory (country, cityName, temp, humidity, seaLevel, windSpeed) VALUES (?, ?, ?, ?, ?, ?)", (country, cityName, temperature, humidity, pressure, windSpeed))
    connection.commit()

    print("Data has been saved to the database!")

# Helper function for viewing database data. Acquires and prints out all the rows in the table.

def viewDatabase():

    cursor.execute("SELECT *  FROM weatherHistory")

    rows = cursor.fetchall()

    print("---Weather History---")

    for row in rows:
        print(f"Row ID: {row[0]} Country: {row[1]} City: {row[2]} Temperature (F): {row[3]} Humidity: {row[4]} Pressure (hPA): {row[5]} Wind Speed (mph): {row[6]} Date: {row[7]}")

    print("---------------------")

# Helper function allows the user to replace a specific data value in a SQL table.
# The user inputs the row they want to update the data of, the city is taken from that row and the SQL data's row is updated with new API data.

def updateDatabase():

    viewDatabase()

    userInput = input("Enter the rowID you would like to update: ")
    
    cursor.execute("SELECT cityName FROM weatherHistory WHERE rowID = ?", (userInput,))

    result = cursor.fetchone()

    if result:
        cityName = result[0]
        completeURL = f"{BASEURL}q={cityName}&appid={WEATHERAPIKEY}&units=imperial"

        apiData = apiConnect(completeURL)

        if apiData:

    # Data is collected and fragmented one more time.

            country = apiData['sys']['country'] 

            temperature = apiData['main']['temp'] 

            humidity = apiData['main']['humidity'] 

            pressure = apiData['main']['pressure']

            windSpeed = apiData['wind']['speed']

        # Once the data is ready the table is updated.

        cursor.execute("UPDATE weatherHistory  SET country = ?, cityName = ?, temp = ?, humidity = ?, seaLevel = ?, windSpeed = ?, requestDateAndTime = CURRENT_TIMESTAMP WHERE id = ?", (country, cityName, temperature, humidity, pressure, windSpeed, userInput))

        connection.commit()
    
    else:
        print("Invalid data, please try again.")

# A helper function assists with getting rid of a certain row, the user selects which row is deleted from the SQL table.
# The view function is automatically called for the user's convinience.

def deleteRow():
    
    viewDatabase()

    try:
        rowID = int(input("Enter the ID of the row you want to delete: "))

        cursor.execute("DELETE FROM weatherHistory WHERE id = ?", (rowID,))
        connection.commit()
          
        print(f"Row #{rowID} was deleted.")

    except ValueError:
        print("The given ID was invalid, please try again.")

# Helper function for converting the database and exporting it in either csv or json.
# It starts off by collecting basic data.

def exportData():

    cursor = connection.cursor()
    cursor.execute("SELECT *  FROM weatherHistory")
    rows = cursor.fetchall()
    titles = ["country", "cityName", "temp", "humidity", "seaLevel", "windSpeed", "requestDateAndTime"]

    chosenFormat = input("Please enter the format you would like to export the table (csv or json): ")

    # If the user chooses csv, the title and rows are written to a csv file.

    if(chosenFormat == "csv"):
        with open("weatherData.csv", "w", newline="") as csvFile:
            writer = csv.writer(csvFile)
            writer.writerow(titles)
            writer.writerows(rows)

        csvFile.close()

        print("Data has been exported in csv format.")

    # If the user chooses JSON a list is created, then has the data from each row appended to it. Once the list is finalized it is written to a JSON file.

    elif(chosenFormat == "json"):
        dataList = []

        for row in rows:
            data = {"id" : row[0], "country" : row[1], "cityName" : row[2], "temp" : row[3], "humidity" : row[4], "pressure (hPA)" : row[5], "wind speed" : row[6], "date" : row[7]}
            dataList.append(data)
        with open("weatherData.json", "w") as jsonFile:
            json.dump(dataList, jsonFile, indent=4)

        print("Data has been exported in json format.")
        
    # If the user inputs an invalid format the export function aborts.

    else:
        print("No proper format selection, aborting export.")

# MAIN MENU FUNCTION

# The client is given a menu that instructs them on how they can interact with the database.

# Because of the small scale I choose to use while True loops instead of flags. Also a few of these options were added later which is why seemed out of order.

while (True):

    print("Please select one of the following options.")
    print("ADD  | ZIPCODE        : 1")
    print("ADD  | CITY           : 2")
    print("ADD  | GPSCOORDINATES : 3")
    print("VIEW                  : 4")
    print("UPDATE                : 5")
    print("DELETE | ROW          : 6")
    print("EXPORT                : 7")
    print("COMPLETE RESET        : 8")
    print("Exit                  : other integer")

    try:
        userChoice = int(input())

        # The first 3 user choices behave very similiarly with the only significant difference being what data is given.

        if (userChoice == ZIPCODE):
            while(True):
                inputInfo = input("Please enter the country code for the are you want the weather of. (EX: us or eu): ") 
                inputInfo2 = input("Please enter the zipcode of the place you want to see the weather of. (EX: 80203): ")

                if (inputInfo2.isdigit() and len(inputInfo2) == 5 and len(inputInfo) == 2):
                    break;
                print("Invalid Country and/or Zip Code, please insert a 2 Digit Country Code and 5 Digit Numerical Zip Code.")

            # Once the users inputs are collected and validated a completeURL is built and used as an argument for the apiConnect.

            completeURL = f"{BASEURL}zip={inputInfo2},{inputInfo}&appid={WEATHERAPIKEY}&units=imperial"

            apiData = apiConnect(completeURL)

            if apiData:
                databaseAddition(apiData)
            else:
                print("Error connecting to api, Please review input and try again.")

        elif (userChoice == CITY):

            inputInfo = input("Please enter the city name of the place you want to see the weather of: ")

            completeURL = f"{BASEURL}q={inputInfo}&appid={WEATHERAPIKEY}&units=imperial"

            apiData = apiConnect(completeURL)

            if apiData:
                databaseAddition(apiData)
            else:
                print("Error connecting to api, Please review input and try again.")

        elif (userChoice == GPSCOORDINATES):

            print("Please enter the GPS coordinates of the place you want to see the weather of. Longitude, then latitude.")

            inputInfo = input("Longitude: ")

            inputInfo2 = input("Latitude: ")

            completeURL = f"{BASEURL}lat={inputInfo2}&lon={inputInfo}&appid={WEATHERAPIKEY}&units=imperial"

            apiData = apiConnect(completeURL)

            if apiData:
                databaseAddition(apiData)
            else:
                print("Error connecting to api, Please review input and try again.")
            
        # Function accesses the SQL database and allow the user to view data.

        elif (userChoice == VIEW):
            viewDatabase()

        elif (userChoice == UPDATE):
            updateDatabase()

        elif (userChoice == DELETE):
            deleteRow()

        # Function allows the user to export data in csv or json format.

        elif (userChoice == EXPORT):
            exportData()

        # Function that allows the user to completely wipe the table if they want.

        elif (userChoice == COMPLETERESET):
            print("Are you sure you want to delete the table? There is no recovering data. (if so enter 'yes')")
            if (input() == "yes"):
                cursor.execute("DROP TABLE IF EXISTS weatherHistory")
                print("Table has been reset.")
                cursor.execute(" CREATE TABLE IF NOT EXISTS weatherHistory (id INTEGER PRIMARY KEY AUTOINCREMENT, country TEXT, cityName TEXT, temp REAL, humidity INTEGER, seaLevel REAL, windSpeed REAL, requestDateAndTime DATETIME DEFAULT CURRENT_TIMESTAMP) ")
            else:
                print("Deletion Aborted.")

        else:
            print("Exiting Program...")
            break;

        # Error handler, err is kept just to check whats going on if this part of the code gives me issues.
    except ValueError as err:
        print(f"Invalid Input: {err}.")