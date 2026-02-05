from flask import Flask, render_template, request, jsonify, session
import random
import threading
import time
from datetime import datetime
import atexit

app = Flask(__name__)
app.secret_key = 'ipl_auction_secret_key'

bid_lock = threading.Lock()

class Player:
    def __init__(self, name, base_price, role, country, stats=None):
        self.name = name
        self.base_price = base_price
        self.role = role
        self.country = country
        self.stats = stats or {}
        self.sold = False
        self.sold_price = 0
        self.sold_to = None

class Team:
    def __init__(self, name, budget=1000000000):
        self.name = name
        self.budget = budget
        self.players = []
        self.requirements = {
            'Batsman': 5,
            'Bowler': 5,
            'All-Rounder': 3,
            'Wicket-Keeper': 2
        }

    def can_bid(self, amount):
        return self.budget >= amount
    
    def add_player(self, player, price):
        self.players.append(player)
        self.budget -= price
        if player.role in self.requirements:
            self.requirements[player.role] -= 1
teams = [
    Team("Mumbai Indians"),
    Team("Chennai Super Kings"),
    Team("Royal Challengers Bangalore"),
    Team("Kolkata Knight Riders"),
    Team("Delhi Capitals"),
    Team("Punjab Kings"),
    Team("Rajasthan Royals"),
    Team("Sunrisers Hyderabad")
]

real_players = [
    Player("Virat Kohli", 20000000, "Batsman", "India", 
           {"batting_avg": 38.16, "strike_rate": 137.96, "matches": 237, "runs": 7263}),
    Player("Rohit Sharma", 18000000, "Batsman", "India",
           {"batting_avg": 30.30, "strike_rate": 139.97, "matches": 243, "runs": 6211}),
    Player("David Warner", 15000000, "Batsman", "Australia",
           {"batting_avg": 42.01, "strike_rate": 140.13, "matches": 176, "runs": 6397}),
    Player("KL Rahul", 16000000, "Batsman", "India",
           {"batting_avg": 46.56, "strike_rate": 135.38, "matches": 118, "runs": 4163}),
    Player("Shubman Gill", 12000000, "Batsman", "India",
           {"batting_avg": 37.89, "strike_rate": 134.07, "matches": 91, "runs": 3040}),
    
    Player("Jasprit Bumrah", 15000000, "Bowler", "India",
           {"bowling_avg": 22.94, "economy": 7.39, "matches": 120, "wickets": 145}),
    Player("Rashid Khan", 14000000, "Bowler", "Afghanistan",
           {"bowling_avg": 20.68, "economy": 6.67, "matches": 109, "wickets": 139}),
    Player("Kagiso Rabada", 13000000, "Bowler", "South Africa",
           {"bowling_avg": 21.40, "economy": 8.42, "matches": 69, "wickets": 106}),
    Player("Yuzvendra Chahal", 10000000, "Bowler", "India",
           {"bowling_avg": 21.57, "economy": 7.67, "matches": 145, "wickets": 187}),
    Player("Mohammed Shami", 9000000, "Bowler", "India",
           {"bowling_avg": 24.71, "economy": 8.43, "matches": 109, "wickets": 127}),
    
    Player("Hardik Pandya", 18000000, "All-Rounder", "India",
           {"batting_avg": 29.44, "strike_rate": 147.34, "bowling_avg": 30.44, "economy": 8.82, 
            "matches": 123, "runs": 2309, "wickets": 53}),
    Player("Ben Stokes", 17000000, "All-Rounder", "England",
           {"batting_avg": 25.06, "strike_rate": 134.50, "bowling_avg": 34.38, "economy": 8.56,
            "matches": 45, "runs": 935, "wickets": 28}),
    Player("Ravindra Jadeja", 15000000, "All-Rounder", "India",
           {"batting_avg": 26.36, "strike_rate": 127.70, "bowling_avg": 29.58, "economy": 7.60,
            "matches": 226, "runs": 2692, "wickets": 152}),
    Player("Glenn Maxwell", 14000000, "All-Rounder", "Australia",
           {"batting_avg": 25.71, "strike_rate": 157.62, "bowling_avg": 33.42, "economy": 8.16,
            "matches": 124, "runs": 2719, "wickets": 31}),
    Player("Andre Russell", 13000000, "All-Rounder", "West Indies",
           {"batting_avg": 29.57, "strike_rate": 177.88, "bowling_avg": 24.63, "economy": 9.22,
            "matches": 112, "runs": 2262, "wickets": 96}),
    
    Player("MS Dhoni", 12000000, "Wicket-Keeper", "India",
           {"batting_avg": 39.20, "strike_rate": 135.20, "catches": 140, "stumpings": 42, 
            "matches": 250, "runs": 5082}),
    Player("Rishabh Pant", 15000000, "Wicket-Keeper", "India",
           {"batting_avg": 34.61, "strike_rate": 147.96, "catches": 74, "stumpings": 16,
            "matches": 98, "runs": 2838}),
    Player("Sanju Samson", 10000000, "Wicket-Keeper", "India",
           {"batting_avg": 28.93, "strike_rate": 136.65, "catches": 68, "stumpings": 16,
            "matches": 152, "runs": 3888}),
    Player("Jos Buttler", 16000000, "Wicket-Keeper", "England",
           {"batting_avg": 37.58, "strike_rate": 148.34, "catches": 58, "stumpings": 12,
            "matches": 96, "runs": 3223}),
    Player("Quinton de Kock", 14000000, "Wicket-Keeper", "South Africa",
           {"batting_avg": 31.85, "strike_rate": 133.91, "catches": 80, "stumpings": 15,
            "matches": 96, "runs": 2907})
]

players = real_players.copy()

auction_state = {
    "current_player": None,
    "current_bid": 0,
    "winning_team": None,
    "bid_history": [],
    "auction_active": False,
    "player_queue": players.copy(),
    "bid_increment": 1000000,  
    "announcements": [],
    "passed_teams": set(),
    "last_bid_time": time.time()
}

@app.route('/')
def index():
    return render_template('ipl.html')

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    team_name = data.get('team_name')
    
    if team_name in [team.name for team in teams]:
        session['team_name'] = team_name
        return jsonify({"status": "success", "team": team_name})
    return jsonify({"status": "error", "message": "Invalid team"}), 401

@app.route('/logout', methods=['POST'])
def logout():
    session.pop('team_name', None)
    return jsonify({"status": "success"})

@app.route('/players/all', methods=['GET'])
def get_all_players():
    return jsonify({
        "players": [
            {
                "name": p.name,
                "role": p.role,
                "country": p.country,
                "base_price": p.base_price,
                "stats": p.stats,
                "sold": p.sold,
                "sold_price": p.sold_price,
                "sold_to": p.sold_to
            } for p in players
        ]
    })

@app.route('/players/available', methods=['GET'])
def get_available_players():
    available_players = [p for p in players if not p.sold]
    return jsonify({
        "players": [
            {
                "name": p.name,
                "role": p.role,
                "country": p.country,
                "base_price": p.base_price,
                "stats": p.stats
            } for p in available_players
        ],
        "count": len(available_players)
    })

@app.route('/players/select_top', methods=['POST'])
def select_top_players():
    try:
        count = int(request.json.get('count', 50))
        available_players = [p for p in players if not p.sold]
        count = min(count, len(available_players))
        selected_players = random.sample(available_players, count)
        auction_state["player_queue"] = selected_players.copy()
        
        return jsonify({
            "status": "success",
            "message": f"Selected {count} players for auction",
            "selected_players": [
                {
                    "name": p.name,
                    "role": p.role,
                    "country": p.country,
                    "base_price": p.base_price,
                    "stats": p.stats
                } for p in selected_players
            ]
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400

@app.route('/auction/status')
def auction_status():
    team_name = session.get('team_name')
    team = next((t for t in teams if t.name == team_name), None) if team_name else None
    
    return jsonify({
        "auction_active": auction_state["auction_active"],
        "current_player": {
            "name": auction_state["current_player"].name if auction_state["current_player"] else None,
            "role": auction_state["current_player"].role if auction_state["current_player"] else None,
            "country": auction_state["current_player"].country if auction_state["current_player"] else None,
            "stats": auction_state["current_player"].stats if auction_state["current_player"] else None,
            "base_price": auction_state["current_player"].base_price if auction_state["current_player"] else None
        },
        "current_bid": auction_state["current_bid"],
        "winning_team": auction_state["winning_team"].name if auction_state["winning_team"] else None,
        "bid_history": [{
            "team": b["team"].name,
            "amount": b["amount"],
            "time": b["time"]
        } for b in auction_state["bid_history"][-5:]],
        "team": {
            "name": team.name if team else None,
            "budget": team.budget if team else None,
            "players": [{"name": p.name, "price": p.sold_price} for p in team.players] if team else [],
            "player_count": len(team.players) if team else 0
        },
        "next_players": [p.name for p in auction_state["player_queue"][:3]],
        "announcements": auction_state["announcements"][-3:]  
    })

@app.route('/auction/start', methods=['POST'])
def start_auction():
    if not session.get('team_name'):
        return jsonify({"status": "error", "message": "Not logged in"}), 401
    
    auction_state["auction_active"] = True
    auction_state["player_queue"] = [p for p in players if not p.sold]
    random.shuffle(auction_state["player_queue"])
    auction_state["announcements"].append("Auction started!")
    
    if not any(t.is_alive() for t in threading.enumerate() if t.name == 'auction_thread'):
        auction_thread = threading.Thread(target=run_auction, name='auction_thread')
        auction_thread.daemon = True
        auction_thread.start()
    
    return jsonify({"status": "success", "message": "Auction started"})

@app.route('/auction/bid', methods=['POST'])
def place_bid():
    if not auction_state["auction_active"]:
        return jsonify({"status": "error", "message": "Auction not active"}), 400
    
    team_name = session.get('team_name')
    if not team_name:
        return jsonify({"status": "error", "message": "Not logged in"}), 401
    
    team = next((t for t in teams if t.name == team_name), None)
    if not team:
        return jsonify({"status": "error", "message": "Team not found"}), 404
    
    with bid_lock:
        if len(auction_state["bid_history"]) >= 3:
            increment = 2000000 
        else:
            increment = auction_state["bid_increment"]
        
        new_bid = auction_state["current_bid"] + increment
        
        if not team.can_bid(new_bid):
            return jsonify({"status": "error", "message": "Not enough budget"}), 400
        
        auction_state["current_bid"] = new_bid
        auction_state["winning_team"] = team
        bid_entry = {
            "team": team,
            "amount": new_bid,
            "time": datetime.now().strftime("%H:%M:%S")
        }
        auction_state["bid_history"].append(bid_entry)
        auction_state["last_bid_time"] = time.time()
        
        return jsonify({
            "status": "success",
            "new_bid": new_bid  
        })

@app.route('/auction/pass', methods=['POST'])
def pass_bid():
    team_name = session.get('team_name')
    if not team_name:
        return jsonify({"status": "error", "message": "Not logged in"}), 401
    
    with bid_lock:
        auction_state["passed_teams"].add(team_name)
        return jsonify({"status": "success"})  

def run_auction():
    try:
        while auction_state["player_queue"] and auction_state["auction_active"]:
            auction_state["passed_teams"] = set()
            auction_state["current_player"] = auction_state["player_queue"].pop(0)
            auction_state["current_bid"] = auction_state["current_player"].base_price
            auction_state["winning_team"] = None
            auction_state["bid_history"] = []
            
            threading.Thread(target=ai_bidding, daemon=True).start()

            auction_state["last_bid_time"] = time.time()

            while time.time() - auction_state["last_bid_time"] < 1.5 and auction_state["auction_active"]:
                time.sleep(1)
            if auction_state["winning_team"]:
                auction_state["winning_team"].add_player(
                    auction_state["current_player"],
                    auction_state["current_bid"]
                )
                auction_state["current_player"].sold = True
                auction_state["current_player"].sold_price = auction_state["current_bid"]
                auction_state["current_player"].sold_to = auction_state["winning_team"].name
                
                announcement = f"SOLD! {auction_state['current_player'].name} to {auction_state['winning_team'].name} for ₹{auction_state['current_bid']:,}"
                auction_state["announcements"].append(announcement)

            
            auction_state["current_player"] = None
            auction_state["current_bid"] = 0
            auction_state["winning_team"] = None
            time.sleep(1)

    except Exception as e:
        print(f"Error in auction thread: {e}")
    finally:
        auction_state["auction_active"] = False
        auction_state["announcements"].append("Auction completed!")

def ai_bidding():
    while auction_state["auction_active"] and auction_state["current_player"]:
        time.sleep(random.uniform(0.75, 2))
        
        with bid_lock:
            if not auction_state["auction_active"] or not auction_state["current_player"]:
                break
            
            if (time.time() - auction_state["last_bid_time"] > 0.8 and
                (len(auction_state["bid_history"]) > 0 or random.random() > 0.4)):
                
                eligible_teams = [
                    t for t in teams 
                    if (t.can_bid(auction_state["current_bid"] + auction_state["bid_increment"]) and
                        t.name not in auction_state["passed_teams"] and
                        t != auction_state["winning_team"] and
                        (auction_state["current_player"].role in t.requirements and 
                               t.requirements[auction_state["current_player"].role] > 0))
                    ]

                if eligible_teams:
                    team = random.choice(eligible_teams)
                    if len(auction_state["bid_history"]) >= 3:
                        increment = 2000000
                    else:
                        increment = auction_state["bid_increment"]
                    
                    new_bid = auction_state["current_bid"] + increment
                    auction_state["current_bid"] = new_bid
                    auction_state["winning_team"] = team
                    auction_state["bid_history"].append({
                        "team": team,
                        "amount": new_bid,
                        "time": datetime.now().strftime("%H:%M:%S"),
                        "ai": True
                    })
                    auction_state["last_bid_time"] = time.time()

def cleanup():
    auction_state["auction_active"] = False
    print("Performing cleanup...")

atexit.register(cleanup)

if __name__ == '__main__':
    app.run(debug=True, threaded=True, use_reloader=False)
