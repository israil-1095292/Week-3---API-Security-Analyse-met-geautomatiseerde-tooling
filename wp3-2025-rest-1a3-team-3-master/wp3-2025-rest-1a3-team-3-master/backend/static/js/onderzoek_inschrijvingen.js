$(document).ready(function() {
    $("#checkInschrijvingen").click(function() {
        var apiKey = $("#apiKey").val(); // Haal de waarde van de API Key

        if (!apiKey) {
            alert("Voer een API-sleutel in.");
            return;
        }

        // Toon het laadbericht
        $("#loading").show();
        $("#inschrijvingenContainer").empty(); // Maak de container leeg
        $("#noResults").hide(); // Verberg de geen-resultaten melding

        $.ajax({
            url: "/api/inschrijvingen",  // API endpoint voor inschrijvingen
            type: "GET",
            headers: {
                "X-API-Key": apiKey  // Gebruik de ingevulde API-sleutel
            },
            success: function(response) {
                $("#loading").hide();  // Verberg het laadbericht

                // Controleer of er geen resultaten zijn
                if (response.length === 0) {
                    $("#noResults").show();  // Toon de melding als geen inschrijvingen
                } else {
                    // Als er wel resultaten zijn, voeg ze toe aan de container
                    response.forEach(function(inschrijving) {
                        $("#inschrijvingenContainer").append(
                            `<div class="onderzoek-item">
                                <div>
                                    <h3>${inschrijving.onderzoek_naam}</h3>
                                    <p><strong>Ervaringsdeskundige:</strong> ${inschrijving.ervaringsdeskundige_naam}</p>
                                    <p><strong>Email:</strong> ${inschrijving.email}</p>
                                    <p><strong>Geboortedatum:</strong> ${inschrijving.geboortedatum}</p>
                                    <p><strong>Goedgekeurd:</strong> ${inschrijving.goedgekeurd ? "Ja" : "Nee"}</p>
                                </div>
                            </div>`
                        );
                    });
                }
            },
            error: function(xhr, status, error) {
                alert("Fout bij ophalen inschrijvingen: " + error);
                $("#loading").hide();  // Verberg het laadbericht bij een fout
            }
        });
    });
});
