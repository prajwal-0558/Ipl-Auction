# IPL Auction System

## Project Summary

The IPL Auction System is a full-stack web application that simulates a
real-time cricket player auction similar to the Indian Premier League
(IPL) auction process. The system enables multiple teams to bid for
players within budget constraints while maintaining role-based team
composition requirements.

The application demonstrates real-time state management, concurrent
processing, REST API design, and backend-driven simulation logic using
Python and Flask.

------------------------------------------------------------------------

## Key Highlights

-   Designed and implemented a real-time auction simulation engine\
-   Developed RESTful APIs for live bidding and auction monitoring\
-   Implemented multi-threaded auction flow for real-time player
    processing\
-   Built AI-based automated bidding logic for realistic simulation\
-   Implemented session-based authentication for team-level access
    control\
-   Designed scalable backend architecture for real-time auction state
    management

------------------------------------------------------------------------

## Technical Skills Demonstrated

### Backend Development

-   Python programming\
-   Flask web framework\
-   REST API design and development\
-   Session management\
-   JSON-based data communication

### System Design and Concepts

-   Multi-threading and concurrency\
-   Real-time simulation logic\
-   State management\
-   Client-server architecture

### Frontend Integration

-   HTML\
-   CSS\
-   JavaScript\
-   API integration with backend

------------------------------------------------------------------------

## System Architecture Overview

The system follows a client-server architecture:

-   Frontend sends auction requests via REST APIs\
-   Backend maintains auction state in memory\
-   Auction engine runs using multi-threading\
-   AI module simulates competing team bids\
-   Session layer manages team authentication

------------------------------------------------------------------------

## Core Functional Modules

### Auction Engine

-   Controls player queue processing\
-   Manages auction timers\
-   Updates winning bids and team ownership

### Bidding System

-   Manual team bidding via API\
-   Dynamic bid increment logic\
-   Budget validation before bid placement

### AI Bidding Module

-   Simulates realistic auction competition\
-   Considers team budget and role requirements\
-   Generates timed automated bids

### Team and Player Management

-   Maintains team budgets and squad composition\
-   Tracks sold and unsold players\
-   Stores player performance statistics

------------------------------------------------------------------------

## Tech Stack

Backend: - Python - Flask - Threading

Frontend: - HTML - CSS - JavaScript

Concepts: - REST APIs - Concurrency - Real-time processing -
Session-based authentication

------------------------------------------------------------------------

## Installation and Execution

Clone Repository:

    git clone https://github.com/your-username/your-repo-name.git
    cd your-repo-name

Install Dependencies:

    pip install flask

Run Application:

    python ipl.py

Access Application:

    http://127.0.0.1:5000

------------------------------------------------------------------------

## Sample API Endpoints

  Endpoint          Method   Purpose
  ----------------- -------- --------------------
  /login            POST     Team login
  /auction/start    POST     Start auction
  /auction/bid      POST     Place bid
  /auction/status   GET      Live auction state
  /players/all      GET      Player dataset

------------------------------------------------------------------------

## Learning Outcomes

-   Practical understanding of real-time system simulation\
-   Experience implementing concurrent backend processes\
-   Hands-on exposure to REST API architecture\
-   Understanding of session-based authentication\
-   Exposure to AI-based decision simulation logic

------------------------------------------------------------------------

## Future Scope

-   Database integration (MySQL / MongoDB)\
-   WebSocket-based real-time updates\
-   Cloud deployment (AWS / Azure)\
-   Admin dashboard for auction control\
-   Multiplayer online auction rooms

------------------------------------------------------------------------

## Author

Prajwal

------------------------------------------------------------------------

## Note

This project was developed for learning system design, backend
development, and real-time simulation concepts.
