document.addEventListener("DOMContentLoaded", function () {
    const teamSelect = document.getElementById("teamSelect");
    const playersList = document.getElementById("playersList");
    const bidButton = document.getElementById("bidButton");
    const incrementButton = document.getElementById("incrementBidButton"); // Add this
    const currentBidDisplay = document.getElementById("currentBid");

    let selectedTeam = "";
    let selectedPlayer = null;
    let currentBidAmount = 0;

    // Fetch teams and populate dropdown
    fetch("/teams")
        .then(response => response.json())
        .then(teams => {
            teams.forEach(team => {
                const option = document.createElement("option");
                option.value = team;
                option.textContent = team;
                teamSelect.appendChild(option);
            });
        })
        .catch(error => console.error("Error loading teams:", error));

    // Update selected team when dropdown changes
    teamSelect.addEventListener("change", function () {
        selectedTeam = teamSelect.value;
        checkBidEligibility();
    });

    // Fetch players and display them
    fetch("/players")
        .then(response => response.json())
        .then(players => {
            players.forEach(player => {
                const li = document.createElement("li");
                li.textContent = `${player.name} - Base Price: ${formatPrice(player.base_price)} - Role: ${player.role}`;
                li.dataset.player = JSON.stringify(player);
               
                li.addEventListener("click", function () {
                    document.querySelectorAll("#playersList li").forEach(li => li.classList.remove("selected"));
                    this.classList.add("selected");

                    selectedPlayer = JSON.parse(this.dataset.player);
                    currentBidAmount = selectedPlayer.base_price; // Set initial bid
                    updateBidDisplay();
                    checkBidEligibility();
                });

                playersList.appendChild(li);
            });
        })
        .catch(error => console.error("Error loading players:", error));

    // Handle bid button click
    bidButton.addEventListener("click", function () {
        if (!selectedTeam || !selectedPlayer) {
            alert("Please select a team and a player first!");
            return;
        }

        bidButton.disabled = true; // Disable button while processing

        fetch("/bid", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ team: selectedTeam, player: selectedPlayer.name, bid: currentBidAmount })
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                alert(data.error);
            } else {
                alert(data.message);
                selectedPlayer.base_price = data.new_bid;  
                currentBidAmount = data.new_bid;
                updateBidDisplay();
            }
        })
        .catch(error => {
            console.error("Error placing bid:", error);
            alert("Failed to place bid. Please try again.");
        })
        .finally(() => {
            bidButton.disabled = false;
        });
    });

    // Handle increment button click
    incrementButton.addEventListener("click", function () {
        if (!selectedPlayer) {
            alert("Select a player before increasing the bid.");
            return;
        }
        currentBidAmount += 1000000; // Increment bid by 10 Lakhs
        updateBidDisplay();
    });

    function updateBidDisplay() {
        currentBidDisplay.textContent = `Current Bid for ${selectedPlayer.name}: ${formatPrice(currentBidAmount)}`;
    }

    function checkBidEligibility() {
        bidButton.disabled = !selectedTeam || !selectedPlayer;
    }

    function formatPrice(price) {
        const crores = Math.floor(price / 10000000);
        const lakhs = Math.floor((price % 10000000) / 100000);
        return `${crores} Cr ${lakhs} Lakhs`;
    }
});
