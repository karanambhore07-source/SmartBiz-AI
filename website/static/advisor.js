const advisorButton = document.getElementById("advisorButton");
const advisorResults = document.getElementById("advisorResults");

if (advisorButton && advisorResults) {
    advisorButton.addEventListener("click", function () {

        advisorButton.disabled = true;
        advisorButton.textContent = "Generating Insights...";

        advisorResults.innerHTML = "<p>Analyzing your business data...</p>";

        fetch("/api/business-advisor")
            .then(response => {
                if (!response.ok) {
                    throw new Error("Failed to generate business insights");
                }
                return response.json();
            })
            .then(data => {
                if (data.status !== "success") {
                    throw new Error(data.message || "Advisor request failed");
                }

                advisorResults.innerHTML = "";

                const heading = document.createElement("h3");
                heading.textContent = "Business Insights";
                advisorResults.appendChild(heading);

                const list = document.createElement("ul");

                data.insights.forEach(insight => {
                    const item = document.createElement("li");
                    item.textContent = insight;
                    list.appendChild(item);
                });

                advisorResults.appendChild(list);
            })
            .catch(error => {
                advisorResults.textContent = error.message;
            })
            .finally(() => {
                advisorButton.disabled = false;
                advisorButton.textContent = "Generate Business Insights";
            });
    });
}