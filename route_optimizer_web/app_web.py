from flask import Flask, render_template, request, url_for
import folium
import os
from math import radians, sin, cos, sqrt, atan2

app = Flask(__name__)

# Tamil Nadu district coordinates
city_coords = {
    "Chennai": [13.0827, 80.2707],
    "Kanchipuram": [12.8342, 79.7036],
    "Vellore": [12.9165, 79.1325],
    "Villupuram": [11.9395, 79.4924],
    "Cuddalore": [11.7447, 79.7680],
    "Salem": [11.6643, 78.1460],
    "Erode": [11.3410, 77.7172],
    "Namakkal": [11.2207, 78.1652],
    "Coimbatore": [11.0168, 76.9558],
    "Dindigul": [10.3673, 77.9803],
    "Karur": [10.9601, 78.0766],
    "Trichy": [10.7905, 78.7047],
    "Thanjavur": [10.7870, 79.1378],
    "Madurai": [9.9252, 78.1198],
    "Theni": [10.0104, 77.4768],
    "Ramanathapuram": [9.3716, 78.8308],
    "Tirunelveli": [8.7139, 77.7567],
    "Tuticorin": [8.7642, 78.1348],
    "Nagercoil": [8.1782, 77.4348],
    "Krishnagiri": [12.5193, 78.2137],
}

# Roughly connected district chains (for route simulation)
routes = [
    ["Chennai", "Kanchipuram", "Vellore", "Krishnagiri", "Salem", "Erode", "Coimbatore"],
    ["Chennai", "Villupuram", "Cuddalore", "Thanjavur", "Trichy", "Karur", "Dindigul", "Madurai", "Tirunelveli", "Nagercoil"],
    ["Salem", "Namakkal", "Karur", "Dindigul", "Madurai", "Theni", "Ramanathapuram", "Tuticorin", "Tirunelveli"]
]

# Haversine distance (km)
def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2)**2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    return R * c

def find_route(start, end):
    for r in routes:
        if start in r and end in r:
            si, ei = r.index(start), r.index(end)
            if si < ei:
                return r[si:ei + 1]
            else:
                return r[ei:si + 1][::-1]
    # fallback direct route
    return [start, end]

@app.route('/', methods=['GET', 'POST'])
def index():
    route_generated = False
    map_url = None
    distance_km = None
    fuel_data = None
    path_description = ""
    route_points = []

    if request.method == 'POST':
        start = request.form['start']
        end = request.form['end']

        if start in city_coords and end in city_coords:
            # find districts along route
            route_points = find_route(start, end)
            total_distance = 0

            # compute total distance
            for i in range(len(route_points) - 1):
                c1, c2 = city_coords[route_points[i]], city_coords[route_points[i + 1]]
                total_distance += haversine(c1[0], c1[1], c2[0], c2[1])

            distance_km = round(total_distance, 2)
            travel_time_hr = distance_km / 60
            hours = int(travel_time_hr)
            minutes = int((travel_time_hr - hours) * 60)
            travel_time_str = f"{hours} hr {minutes} min"

            fuel_data = {
                "Petrol": round(distance_km / 18, 2),
                "Diesel": round(distance_km / 22, 2),
                "LPG": round(distance_km / 14, 2),
                "Time": travel_time_str
            }

            # map setup
            coords = [city_coords[c] for c in route_points]
            avg_lat = sum([c[0] for c in coords]) / len(coords)
            avg_lon = sum([c[1] for c in coords]) / len(coords)
            m = folium.Map(location=[avg_lat, avg_lon], zoom_start=7, tiles="CartoDB positron")

            # Mark all districts
            for i, city in enumerate(route_points):
                color = "green" if i == 0 else "red" if i == len(route_points) - 1 else "blue"
                folium.Marker(
                    location=city_coords[city],
                    popup=f"{i + 1}. {city}",
                    icon=folium.Icon(color=color)
                ).add_to(m)

            # Add path lines
            folium.PolyLine(coords, color="yellow", weight=5, opacity=0.8).add_to(m)

            os.makedirs('static', exist_ok=True)
            map_path = os.path.join('static', 'map.html')
            m.save(map_path)

            route_generated = True
            map_url = url_for('static', filename='map.html')
            path_description = " → ".join(route_points)

    return render_template('index.html',
                           cities=city_coords.keys(),
                           route_generated=route_generated,
                           map_url=map_url,
                           distance=distance_km,
                           fuel=fuel_data,
                           path=path_description,
                           route_points=route_points)

if __name__ == '__main__':
    os.makedirs('static', exist_ok=True)
    app.run(debug=True)
