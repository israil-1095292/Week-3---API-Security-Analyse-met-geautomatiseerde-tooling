    $(document).ready(function() {
    $("#checkStatus").click(function() {
        var apiKey = $("#apiKey").val(); // Haal de waarde van de API Key

        if (!apiKey) {
            alert("Voer een API-sleutel in.");
            return;
        }

        // Toon het laadbericht
        $("#loading").show();
        $("#statusContainer").empty(); // Maak de container leeg
        $("#noResults").hide(); // Verberg de geen-resultaten melding

        $.ajax({
            url: "/api/status",
            type: "GET",
            headers: {
                "X-API-Key": apiKey  // Gebruik de ingevulde API-sleutel
            },
            success: function(response) {
                $("#loading").hide();  // Verberg het laadbericht

                // Controleer of er geen resultaten zijn
                if (response.length === 0) {
                    $("#noResults").show();  // Toon de melding als geen onderzoeken
                } else {
                    // Als er wel resultaten zijn, voeg ze toe aan de container
                    response.forEach(function(onderzoek) {
                        $("#statusContainer").append(
                            `<div class="onderzoek-item">
                                <div>
                                    <h3>${onderzoek.naam}</h3>
                                    <p>Status: <strong>${onderzoek.status}</strong></p>
                                </div>
                            </div>`
                        );
                    });
                }
            },
            error: function(xhr, status, error) {
                alert("Fout bij ophalen status: " + error);
                $("#loading").hide();  // Verberg het laadbericht bij een fout
            }
        });
    });
});
