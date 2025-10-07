$(document).ready(function() {
    // API-key opslaan en ophalen van data wanneer de knop wordt ingedrukt
    $("#saveApiKey").click(function() {
        let apiKey = $("#apiKey").val(); // Haal de API-key uit het inputveld
        if (!apiKey) {
            alert("Vul een geldige API-sleutel in.");
            return;
        }

        // Roep de gegevens op zodra de API-key is opgegeven
        haalGegevensOp(apiKey);
    });

    // Functie om zowel inschrijvingen als status op te halen
    function haalGegevensOp(apiKey) {
        if (!apiKey) return;

        $("#loading").show();
        $("#inschrijvingenContainer, #statusContainer").empty();
        $("#noInschrijvingen, #noStatus").hide();

        // Haal inschrijvingen op
        $.ajax({
            url: "/api/inschrijvingen",
            type: "GET",
            headers: { "X-API-Key": apiKey },
            success: function(response) {
                $("#loading").hide();
                if (response.length === 0) {
                    $("#noInschrijvingen").show();
                } else {
                    response.forEach(inschrijving => {
                        $("#inschrijvingenContainer").append(`
                            <div class="onderzoek-item card mb-3 p-3">
                                <h4>${inschrijving.onderzoek_naam}</h4>
                                <p><strong>Ervaringsdeskundige:</strong> ${inschrijving.ervaringsdeskundige_naam}</p>
                                <p><strong>Email:</strong> ${inschrijving.email}</p>
                                <p><strong>Geboortedatum:</strong> ${inschrijving.geboortedatum}</p>
                                <p><strong>Goedgekeurd:</strong> ${inschrijving.goedgekeurd ? "Ja" : "Nee"}</p>
                            </div>
                        `);
                    });
                }
            },
            error: function() {
                $("#loading").hide();
                alert("Fout bij ophalen inschrijvingen.");
            }
        });

        // Haal onderzoekstatus op
        $.ajax({
            url: "/api/status",
            type: "GET",
            headers: { "X-API-Key": apiKey },
            success: function(response) {
                $("#loading").hide();
                if (response.length === 0) {
                    $("#noStatus").show();
                } else {
                    response.forEach(onderzoek => {
                        $("#statusContainer").append(`
                            <div class="onderzoek-item card mb-3 p-3">
                                <h4>${onderzoek.naam}</h4>
                                <p><strong>Status:</strong> ${onderzoek.status}</p>
                            </div>
                        `);
                    });
                }
            },
            error: function() {
                $("#loading").hide();
                alert("Fout bij ophalen onderzoekstatus.");
            }
        });
    }
});
$(document).ready(function() {
    $("#onderzoekForm").submit(function(event) {
        event.preventDefault(); // Voorkom herladen van de pagina

        let apiKey = $("#apiKey").val();
        if (!apiKey) {
            alert("Vul een geldige API-sleutel in.");
            return;
        }
let beperkingen = [];
$("#beperkingen input[type=checkbox]:checked").each(function() {
    beperkingen.push($(this).val());
});

// Nu stuur je de beperkingen als een array naar de backend
let onderzoekData = {
    titel: $("#titel").val(),
    beschrijving: $("#beschrijving").val(),
    datum_vanaf: $("#datum_vanaf").val(),
    datum_tot: $("#datum_tot").val(),
    beloning: $("#beloning").val(),
    type_onderzoek: $("#type_onderzoek").val(),
    doelgroep: $("#doelgroep").val(),
    beperkingen: beperkingen // Verstuur de array van geselecteerde beperkingen
};

        $.ajax({
            url: "/api/onderzoek-aanmaken",
            type: "POST",
            headers: { "X-API-Key": apiKey },
            contentType: "application/json",
            data: JSON.stringify(onderzoekData),
            success: function(response) {
                $("#onderzoekFeedback").html('<div class="alert alert-success">Onderzoek succesvol aangemaakt!</div>');
                $("#onderzoekForm")[0].reset(); // Formulier leegmaken
                haalGegevensOp(apiKey); // Direct status en inschrijvingen verversen
            },
            error: function(xhr) {
                let errorMsg = xhr.responseJSON?.error || "Er is een fout opgetreden.";
                $("#onderzoekFeedback").html('<div class="alert alert-danger">' + errorMsg + '</div>');
            }
        });
    });
});
