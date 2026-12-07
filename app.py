import os
from dataclasses import asdict
from datetime import date

from dotenv import load_dotenv
from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask_login import (
    LoginManager,
    current_user,
    login_required,
    login_user,
    logout_user,
)
from sqlalchemy import select
from werkzeug.security import check_password_hash, generate_password_hash

from GeocodingClient import Destination, GeocodingClient, GeocodingServiceError
from models import Trips, Users, db
from PlacesClient import PlacesClient, PlacesClientError
from PlacesService import PlacesService
from TripService import TripService
from WeatherClient import WeatherClient, WeatherClientError
from WeatherService import WeatherService


load_dotenv()
# API clients
geoapify_api_key = os.getenv("GEOAPIFY_API_KEY")
places_client_api_key = os.getenv("OPENTRIPMAP_API_KEY")
geocoding_client = GeocodingClient(api_key=geoapify_api_key)

weather_client = WeatherClient(10)
weather_service = WeatherService(weather_client=weather_client)

places_client = PlacesClient(api_key=places_client_api_key)
places_service = PlacesService(places_client=places_client)


# App and configs
app = Flask("TripIntel", template_folder="./templates", static_folder="./static")
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///tripintel.db"
db.init_app(app)

# Authentication
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return db.session.execute(
        db.select(Users).filter(Users.id == int(user_id))
    ).scalar_one_or_none()


# ERROR HANDLERS
@app.errorhandler(404)
def page_not_found(error):
    return render_template('404.html'), 404


@app.route('/')
def home():
    return redirect(url_for('dashboard'))

@app.route("/create_trip", methods=["GET", "POST"])
@login_required
def create_trip():

    trip_service = TripService(geocoding_client=geocoding_client)

    if request.method == "POST":
        action = request.form.get("action")
        trip_name = request.form.get("trip_name")
        trip_destination_name = request.form.get("destination")

        currency = request.form.get("currency")
        if action == "search":
            # Search for the destination
            try:
                trip_destinations = trip_service.search_destination(
                    trip_destination_name
                )
                session["destinations"] = [asdict(dest) for dest in trip_destinations]
                return render_template(
                    "create_trip.html",
                    destinations=trip_destinations,
                    trip_name=trip_name,
                    trip_destination_name=trip_destination_name,
                )
            except GeocodingServiceError:
                flash(
                    "Geocoding service unavailabe: Please try again later and make sure you have an active internet connection",
                    "danger",
                )
                return redirect(url_for("create_trip"))
        elif action == "create":
            trip_start_date = date.fromisoformat(request.form.get("start_date"))
            trip_end_date = date.fromisoformat(request.form.get("end_date"))
            trip_budget = float(request.form.get("budget"))
            place_id = request.form.get("place_id")
            print(f"Selected place_id: {place_id}")
            selected_destination = next(
                (
                    dest
                    for dest in session.get("destinations", [])
                    if dest["place_id"] == place_id
                ),
                None,
            )
            trip_destination = (
                Destination(**selected_destination) if selected_destination else None
            )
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
                user=current_user,
            )

            db.session.add(trip)
            db.session.commit()
            print(current_user.id)
            print(trip.user_id)

            print(
                f"Trip created: {trip.trip_name}, Destination: {trip.trip_destination}, Start Date: {trip.start_date}, End Date: {trip.end_date}, Budget: {trip.budget}, Currency: {trip.currency}"
            )

    return render_template("create_trip.html")


@app.route("/edit_trip/<int:trip_id>", methods=["GET", "POST"])
@login_required
def edit_trip(trip_id):
    query = (
        select(Trips).where(Trips.user_id == current_user.id).where(Trips.id == trip_id)
    )
    result = db.session.execute(query).scalar_one_or_none()
    form_data = None
    if result is None:
        abort(404)
    if request.method == "POST":
        action = request.form.get("action")
        form_data = {'trip_name':request.form.get("trip_name"),'currency':request.form.get("currency"), 'budget':request.form.get("budget"), "trip_destination":request.form.get("destination_search"), "start_date":request.form.get("start_date"), "end_date":request.
        form.get("end_date")}
        print(f"action {action}")

        
        if action == "change":
            trip_destination_name = request.form.get("destination_search")
            try:
                print(action)
                trip_service = TripService(geocoding_client=geocoding_client)
                trip_destinations = trip_service.search_destination(
                    trip_destination_name
                )
                session["destinations"] = [asdict(dest) for dest in trip_destinations]
                return render_template(
                    "edit_trip.html",form_data=form_data or {}, trip=result, destinations=trip_destinations
                )

            except GeocodingServiceError:
                flash(
                    "Geocoding service unavailabe: Please try again later and make sure you have an active internet connection",
                    "danger",
                )
            return render_template("edit_trip.html",form_data=form_data or {}, trip=result)


            
        if action == "save":
            place_id = request.form.get("place_id")
            
            selected_destination = next(
                (
                    dest
                    for dest in session.get("destinations",[])
                    if place_id == dest["place_id"]
                ),
                None,
            )
            trip_destination = (
                Destination(**selected_destination) if selected_destination else None
            )

            if trip_destination is None:
                print("Error: Selected destination not found in session.")
                flash("please select one of the destinations","warning")
                return render_template("edit_trip.html",form_data=form_data or {}, trip=result)

            try:
                result.place_id = place_id
                start_date = date.fromisoformat(request.form.get("start_date"))
                end_date = date.fromisoformat(request.form.get("end_date"))
                budget = float(request.form.get("budget"))
                if budget < 0:
                    flash("Budget can Not be Negative.", "danger")
                    return render_template("edit_trip.html",form_data=form_data or {}, trip=result)
                if end_date < start_date:
                    flash("End date cannot be before start date.", "danger")
                    return render_template("edit_trip.html",form_data=form_data or {}, trip=result)

                result.start_date = start_date
                result.end_date = end_date
                result.budget = budget
                result.currency = request.form.get("currency")
                result.trip_name = request.form.get("trip_name")
                result.trip_destination = trip_destination.name
                result.latitude = trip_destination.latitude
                result.longitude = trip_destination.longitude
                result.state = trip_destination.state
                result.country = trip_destination.country
                db.session.commit()
                flash("Update Success", "success")            
                                
                return redirect(url_for("dashboard"))

            except ValueError:
                flash("A field has inccorect value ,please insert correct value")
                return render_template("edit_trip.html",form_data=form_data or {}, trip=result)

    return render_template("edit_trip.html",form_data=form_data or {}, trip=result)



@app.route("/delete/<int:trip_id>" , methods=["POST"])
@login_required
def delete_trip(trip_id):
    statement= select(Trips).where(Trips.id == trip_id).where(Trips.user_id == current_user.id)
    trip = db.session.execute(statement).scalar_one_or_none()
    if trip:
        db.session.delete(trip)
        db.session.commit()
        print('deleted')
        flash("delete success", "success")
        return redirect(url_for('dashboard'))
    else:
        flash("delete failed", "danger")
        abort(404)


@app.route("/dashboard")
@login_required
def dashboard():
    trips = current_user.trips

    return render_template("index.html", trips=trips)


@app.route("/trips/<int:trip_id>", methods=["GET", "POST"])
@login_required
def view_trip(trip_id):
    # Retrieve the requested trip securely
    # Render a template with that trip
    query = (
        select(Trips).where(Trips.user_id == current_user.id).where(Trips.id == trip_id)
    )
    result = db.session.execute(query).scalar_one_or_none()

    if result:
        weather  = None
        places = None
        
        try:   
            weather = weather_service.get_trip_weather_forecast(trip=result)
            

        except WeatherClientError as e:
            flash(f'WeatherClient Error: {e}',category="warning")
        
        try:
            places = places_service.get_nearby_places(trip=result)
            
        except PlacesClientError as e:
            flash(f'PlacesClient Error: {e}',category="warning")
        
        return render_template("view_trip.html", trip=result, weather_forecast=weather, nearby_places=places)
        
    abort(404)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        user = db.session.execute(
            db.select(Users).filter(Users.email == email)
        ).scalar_one_or_none()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash("Logged in successfully!", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid email or password. Please try again.", "danger")
            return render_template("login.html")

    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")
        if password != confirm_password:
            flash("Passwords do not match. Please try again.", "warning")
            return render_template("signup.html")
        user = db.session.execute(
            db.select(Users).filter(Users.email == email)
        ).scalar_one_or_none()
        if not user:
            hashed_password = generate_password_hash(password)
            new_user = Users(
                username=username, email=email, password_hash=hashed_password
            )
            db.session.add(new_user)
            db.session.commit()
            login_user(new_user)
            flash("Account created successfully! You are now logged in.", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Email already exists. Please log in.", "danger")
            return render_template("signup.html")
    return render_template("signup.html")


@app.route('/ping')
def ping():
    return 'ping received'
if __name__ == "__main__":
    app.run("127.0.0.1", port=8080, debug=True)
