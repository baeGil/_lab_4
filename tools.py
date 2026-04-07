from langchain_core.tools import tool

# MOCK DATA — Simulated data for travel system
# Note: Prices have logic (e.g., weekends are more expensive, higher classes are more expensive)

FLIGHTS_DB = {
    ("Hà Nội", "Đà Nẵng"): [
        {"airline": "Vietnam Airlines", "departure": "06:00", "arrival": "07:20", "price": 1_450_000, "class": "economy"},
        {"airline": "Vietnam Airlines", "departure": "14:00", "arrival": "15:20", "price": 2_800_000, "class": "business"},
        {"airline": "VietJet Air",      "departure": "08:30", "arrival": "09:50", "price": 890_000,   "class": "economy"},
        {"airline": "Bamboo Airways",   "departure": "11:00", "arrival": "12:20", "price": 1_200_000, "class": "economy"},
    ],
    ("Hà Nội", "Phú Quốc"): [
        {"airline": "Vietnam Airlines", "departure": "07:00", "arrival": "09:15", "price": 2_100_000, "class": "economy"},
        {"airline": "VietJet Air",      "departure": "10:00", "arrival": "12:15", "price": 1_350_000, "class": "economy"},
        {"airline": "VietJet Air",      "departure": "16:00", "arrival": "18:15", "price": 1_100_000, "class": "economy"},
    ],
    ("Hà Nội", "Hồ Chí Minh"): [
        {"airline": "Vietnam Airlines", "departure": "06:00", "arrival": "08:10", "price": 1_600_000, "class": "economy"},
        {"airline": "VietJet Air",      "departure": "07:30", "arrival": "09:40", "price": 950_000,   "class": "economy"},
        {"airline": "Bamboo Airways",   "departure": "12:00", "arrival": "14:10", "price": 1_300_000, "class": "economy"},
        {"airline": "Vietnam Airlines", "departure": "18:00", "arrival": "20:10", "price": 3_200_000, "class": "business"},
    ],
    ("Hồ Chí Minh", "Đà Nẵng"): [
        {"airline": "Vietnam Airlines", "departure": "09:00", "arrival": "10:20", "price": 1_300_000, "class": "economy"},
        {"airline": "VietJet Air",      "departure": "13:00", "arrival": "14:20", "price": 780_000,   "class": "economy"},
    ],
    ("Hồ Chí Minh", "Phú Quốc"): [
        {"airline": "Vietnam Airlines", "departure": "08:00", "arrival": "09:00", "price": 1_100_000, "class": "economy"},
        {"airline": "VietJet Air",      "departure": "15:00", "arrival": "16:00", "price": 650_000,   "class": "economy"},
    ],
}

HOTELS_DB = {
    "Đà Nẵng": [
        {"name": "Mường Thanh Luxury", "stars": 5, "price_per_night": 1_800_000, "area": "Mỹ Khê",    "rating": 4.5},
        {"name": "Sala Danang Beach",  "stars": 4, "price_per_night": 1_200_000, "area": "Mỹ Khê",    "rating": 4.1},
        {"name": "Christina's Homestay","stars": 3,"price_per_night": 350_000,   "area": "An Thượng",  "rating": 4.3},
        {"name": "Fivitel Danang",     "stars": 3, "price_per_night": 650_000,   "area": "Sơn Trà",    "rating": 4.7},
        {"name": "Memory Hostel",      "stars": 2, "price_per_night": 250_000,   "area": "Hải Châu",   "rating": 4.6},
    ],
    "Phú Quốc": [
        {"name": "Vinpearl Resort",    "stars": 5, "price_per_night": 3_500_000, "area": "Bãi Dài",    "rating": 4.4},
        {"name": "Sol by Meliá",       "stars": 4, "price_per_night": 1_500_000, "area": "Bãi Trường", "rating": 4.2},
        {"name": "Lahana Resort",      "stars": 3, "price_per_night": 800_000,   "area": "Dương Đông",  "rating": 4.0},
        {"name": "9Station Hostel",    "stars": 2, "price_per_night": 200_000,   "area": "Dương Đông",  "rating": 4.5},
    ],
    "Hồ Chí Minh": [
        {"name": "Rex Hotel",          "stars": 5, "price_per_night": 2_800_000, "area": "Quận 1",     "rating": 4.3},
        {"name": "Liberty Central",    "stars": 4, "price_per_night": 1_400_000, "area": "Quận 1",     "rating": 4.1},
        {"name": "Cochin Zen Hotel",   "stars": 3, "price_per_night": 550_000,   "area": "Quận 3",     "rating": 4.4},
        {"name": "The Common Room",    "stars": 2, "price_per_night": 180_000,   "area": "Quận 1",     "rating": 4.6},
    ],
}


def _format_price(price: int) -> str:
    """Format price into Vietnamese currency format (e.g., 1.450.000đ)."""
    return f"{price:,}đ".replace(",", ".")


@tool
def search_flights(origin: str, destination: str) -> str:
    """
    Search for flights between two cities.
    Parameters:
    - origin: departure city (e.g., 'Hà Nội', 'Hồ Chí Minh')
    - destination: arrival city (e.g., 'Đà Nẵng', 'Phú Quốc')
    Returns a list of flights with airline, departure/arrival times, and prices.
    If no route is found, returns a message indicating no flights are available.
    """
    try:
        key = (origin, destination)
        reverse_key = (destination, origin)

        flights = FLIGHTS_DB.get(key)
        direction_note = ""

        if not flights:
            # Try reverse direction
            flights = FLIGHTS_DB.get(reverse_key)
            if flights:
                direction_note = f"\n(Note: Displaying flights from {destination} to {origin} because there is no reverse route in the system.)\n"

        if not flights:
            return f"No flights found from {origin} to {destination}. Please try other routes."

        lines = [f"List of flights from {origin} to {destination}:{direction_note}\n"]
        for i, f in enumerate(flights, 1):
            class_vn = "Economy" if f["class"] == "economy" else "Business"
            lines.append(
                f"{i}. {f['airline']} | {f['departure']} → {f['arrival']} | "
                f"Class: {class_vn} | Price: {_format_price(f['price'])}"
            )

        # Find the cheapest flight
        cheapest = min(flights, key=lambda x: x["price"])
        lines.append(f"\nCheapest: {cheapest['airline']} at {cheapest['departure']} — {_format_price(cheapest['price'])}")

        return "\n".join(lines)

    except Exception as e:
        return f"Error searching for flights: {str(e)}. Please try again."

@tool
def search_hotels(city: str, max_price_per_night: int = 99_999_999) -> str:
    """
    Search for hotels in a city, with optional filtering by maximum price per night.
    Parameters:
    - city: city name (e.g., 'Đà Nẵng', 'Phú Quốc', 'Hồ Chí Minh')
    - max_price_per_night: maximum price per night (VND), default is unlimited
    Returns a list of matching hotels with name, stars, price, area, and rating.
    """
    try:
        hotels = HOTELS_DB.get(city, [])

        if not hotels:
            return f"No hotel data found in {city} in the system. Supported cities: Đà Nẵng, Phú Quốc, Hồ Chí Minh."

        # Filter by maximum price
        filtered = [h for h in hotels if h["price_per_night"] <= max_price_per_night]

        if not filtered:
            budget_str = _format_price(max_price_per_night)
            return (
                f"No hotels found in {city} with price under {budget_str}/night. "
                f"Please try increasing your budget. Cheapest hotel in {city}: "
                f"{_format_price(min(h['price_per_night'] for h in hotels))}/night."
            )

        # Sort by rating in descending order
        filtered.sort(key=lambda x: x["rating"], reverse=True)

        price_note = f" (under {_format_price(max_price_per_night)}/night)" if max_price_per_night < 99_999_999 else ""
        lines = [f"Hotels in {city}{price_note}:\n"]

        for i, h in enumerate(filtered, 1):
            stars_display = "⭐" * h["stars"]
            lines.append(
                f"{i}. {h['name']} {stars_display}\n"
                f"📍 {h['area']} | 💰 {_format_price(h['price_per_night'])}/night | ⭐ Rating: {h['rating']}"
            )

        return "\n".join(lines)

    except Exception as e:
        return f"Error searching for hotels: {str(e)}. Please try again."

@tool
def calculate_budget(total_budget: int, expenses: str) -> str:
    """
    Calculate the remaining budget after deducting expenses.
    Parameters:
    - total_budget: total budget (VND)
    - expenses: string describing expenses, each separated by a comma,
      format 'expense_name:amount' (e.g., 'flight_ticket:890000,hotel:650000')
    Returns a detailed table of expenses and the remaining amount.
    If the budget is exceeded, it will clearly warn the amount of money needed.
    """
    try:
        # Parse expenses string into dict {name: amount}
        expense_dict: dict[str, int] = {}
        if expenses.strip():
            for item in expenses.split(","):
                item = item.strip()
                if ":" not in item:
                    return (
                        f"Error format: Each expense must be in the format 'name:amount'. "
                        f"Error item: '{item}'. Correct example: 'flight_ticket:890000,hotel:650000'"
                    )
                parts = item.split(":", 1)
                name = parts[0].strip().replace("_", " ")
                try:
                    amount = int(float(parts[1].strip()))
                    if amount < 0:
                        return f"Error: Amount cannot be negative (item '{name}': {amount})"
                    expense_dict[name] = amount
                except ValueError:
                    return f"Error: Could not read amount for item '{name}'. Please enter an integer (e.g., 890000)."

        # Calculate total expenses
        total_spent = sum(expense_dict.values())
        remaining = total_budget - total_spent

        # Format detailed table
        lines = ["Budget table:\n"]
        lines.append(f"{'Expense':<25} {'Amount':>15}")
        lines.append(f"{'-'*25} {'-'*15}")

        for name, amount in expense_dict.items():
            name_display = name.capitalize()
            lines.append(f"{name_display:<25} {_format_price(amount):>15}")

        lines.append(f"{'─'*25} {'─'*15}")
        lines.append(f"{'Total expenses':<25} {_format_price(total_spent):>15}")
        lines.append(f"{'Initial budget':<25} {_format_price(total_budget):>15}")
        lines.append(f"{'─'*25} {'─'*15}")

        if remaining >= 0:
            lines.append(f"{'Remaining':<25} {_format_price(remaining):>15}")
            if remaining > 0:
                lines.append(f"\nYou have {_format_price(remaining)} left for food, sightseeing, and shopping!")
        else:
            over = abs(remaining)
            lines.append(f"{'Exceeded budget':<25} {_format_price(over):>15}")
            lines.append(f"\nExceeded budget {_format_price(over)}! Need to adjust the plan:")
            lines.append(f"- Choose cheaper tickets or more affordable hotels")
            lines.append(f"- Or increase the budget by {_format_price(over)}")

        return "\n".join(lines)

    except Exception as e:
        return f"Error calculating budget: {str(e)}. Please check the input format."
