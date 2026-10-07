import os
from datetime import date
from dataclasses import asdict

from dotenv import load_dotenv
from flask import Flask, render_template, request, session

from GeocodingClient import GeocodingClient, Destination
from TripService import TripService
from models import db, Trips, Users


load_dotenv()

geoapify_api_key = os.getenv("GEOAPIFY_API_KEY")

geocoding_client = GeocodingClient(api_key=geoapify_api_key)


app = Flask("TripIntel", template_folder="./templates")
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///tripintel.db"
db.init_app(app)


@app.route("/create_trip", methods=["GET", "POST"])
def create_trip():

    trip_service = TripService(geocoding_client=geocoding_client)

    if request.method == "POST":
        action = request.form.get("action")
        trip_name = request.form.get("trip_name")
        trip_destination_name = request.form.get("destination")
        trip_start_date = date.fromisoformat(request.form.get("start_date"))
        trip_end_date = date.fromisoformat(request.form.get("end_date"))
        trip_budget = float(request.form.get("budget"))
        currency = request.form.get("currency")
        if action == "search":
            # Search for the destination
            trip_destinations = trip_service.search_destination(trip_destination_name)
            session["destinations"] = [asdict(dest) for dest in trip_destinations]
            return render_template(
                "create_trip.html",
                destinations=trip_destinations,
                trip_name=trip_name,
                trip_destination_name=trip_destination_name,
                trip_start_date=trip_start_date,
                trip_end_date=trip_end_date,
                trip_budget=trip_budget,
                currency=currency,
            )

        elif action == "create":
            place_id = request.form.get("place_id")
            print(f"Selected place_id: {place_id}")
            selected_destination =  next((dest for dest in session.get("destinations", []) if dest["place_id"] == place_id), None)
            trip_destination = Destination(**selected_destination) if selected_destination else None
            if trip_destination is None:
                print("Error: Selected destination not found in session.")
                return render_template(
                    "create_trip.html",
                    error="Selected destination not found. Please search again.",
                    trip_name=trip_name,
                    trip_destination_name=trip_destination_name,
                    trip_start_date=trip_start_date,
                    trip_end_date=trip_end_date,
                    trip_budget=trip_budget,
                    currency=currency,
                )
            trip = trip_service.create_trip(
                trip_name=trip_name,
                trip_destination=trip_destination,
                trip_start_date=trip_start_date,
                trip_end_date=trip_end_date,
                trip_budget=trip_budget,
                currency=currency,
                user=db.session.execute(db.select(Users).filter(Users.id == 1)).scalar_one_or_none()
            )

            db.session.add(trip)
            db.session.commit()
            print(trip.id)

            print(f"Trip created: {trip.trip_name}, Destination: {trip.trip_destination}, Start Date: {trip.start_date}, End Date: {trip.end_date}, Budget: {trip.budget}, Currency: {trip.currency}")

    return render_template("create_trip.html")



if __name__ == "__main__":
    app.run("127.0.0.1", port=8080, debug=True)
