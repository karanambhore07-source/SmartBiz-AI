const uploadForm = document.getElementById("uploadForm");
const uploadStatus = document.getElementById("uploadStatus");
const uploadButton = document.getElementById("uploadButton");
const cleanedDownload = document.getElementById("cleanedDownload");
const uploadedKpis = document.getElementById("uploadedKpis");
const dashboardCommand = document.getElementById("dashboardCommand");
const buildDashboardButton = document.getElementById("buildDashboardButton");
const dynamicCanvas = document.getElementById("dynamicDataChart");
const analysisSuggestions = document.getElementById("analysisSuggestions");
const builderControls = document.getElementById("builderControls");
const formulaLeft = document.getElementById("formulaLeft");
const formulaRight = document.getElementById("formulaRight");
const formulaOperator = document.getElementById("formulaOperator");
const useFormula = document.getElementById("useFormula");
const dashboardMetric = document.getElementById("dashboardMetric");
const dashboardDimension = document.getElementById("dashboardDimension");
const dashboardChartType = document.getElementById("dashboardChartType");
const dashboardAggregation = document.getElementById("dashboardAggregation");
const columnSlicers = document.getElementById("columnSlicers");

let dynamicChart = null;
let uploadedAnalysis = null;

function formatNumber(value) {
    return Number(value || 0).toLocaleString("en-IN", {
        maximumFractionDigits: 2
    });
}

if (uploadForm) {
    uploadForm.addEventListener("submit", async function (event) {
        event.preventDefault();
        uploadButton.disabled = true;
        uploadStatus.textContent = "Uploading and cleaning data...";

        const formData = new FormData(uploadForm);

        try {
            const response = await fetch("/api/upload-data", {
                method: "POST",
                body: formData
            });
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.message || "Upload failed");
            }

            uploadStatus.textContent =
                `${data.filename}: ${data.rows} rows, ${data.columns} columns. ` +
                `${data.duplicates_removed} duplicate rows removed.`;

            cleanedDownload.hidden = false;
            cleanedDownload.href =
                "/api/download-cleaned/" + encodeURIComponent(data.cleaned_filename);

            await loadUploadedAnalysis();
        } catch (error) {
            uploadStatus.textContent = error.message;
        } finally {
            uploadButton.disabled = false;
        }
    });
}

async function loadUploadedAnalysis() {
    const response = await fetch("/api/analyze-upload");
    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.message || "Analysis failed");
    }

    uploadedKpis.innerHTML = "";
    data.numeric_columns.slice(0, 4).forEach(function (column) {
        const card = document.createElement("div");
        card.className = "studio-kpi-card";
        const heading = document.createElement("h3");
        heading.textContent = column
            .replace(/_/g, " ")
            .replace(/\b\w/g, function (letter) {
                return letter.toUpperCase();
            });
        card.appendChild(heading);

        const value = document.createElement("strong");
        value.textContent = formatNumber(data.kpis[column].sum);
        card.appendChild(value);
        uploadedKpis.appendChild(card);
    });

    uploadedAnalysis = data;
    analysisSuggestions.hidden = false;
    builderControls.hidden = false;
    populateSelect(formulaLeft, data.numeric_columns, false);
    populateSelect(formulaRight, data.numeric_columns, false);
    populateSelect(dashboardMetric, data.numeric_columns, false);
    populateSelect(dashboardDimension, data.text_columns, true);
    populateSlicers(data.columns);
    renderSuggestions(data.suggestions);
}

function populateSelect(select, values, allowNone) {
    select.innerHTML = "";
    if (allowNone) {
        const allOption = document.createElement("option");
        allOption.value = "";
        allOption.textContent = "No grouping (total)";
        select.appendChild(allOption);
    }

    values.forEach(function (value) {
        const option = document.createElement("option");
        option.value = value;
        option.textContent = value.replace(/_/g, " ");
        select.appendChild(option);
    });
}

function populateSlicers(columns) {
    columnSlicers.innerHTML = "";
    columns.forEach(function (column) {
        const label = document.createElement("label");
        label.className = "slicer-control";
        const title = document.createElement("span");
        title.textContent = column.name.replace(/_/g, " ");
        label.appendChild(title);

        if (column.type === "number") {
            const range = document.createElement("div");
            range.className = "range-inputs";
            ["minimum", "maximum"].forEach(function (bound) {
                const input = document.createElement("input");
                input.type = "number";
                input.dataset.column = column.name;
                input.dataset.bound = bound;
                input.placeholder = bound === "minimum" ? "Min" : "Max";
                input.value = column[bound];
                range.appendChild(input);
            });
            label.appendChild(range);
        } else if (column.unique_count > 100) {
            const input = document.createElement("input");
            input.type = "text";
            input.dataset.column = column.name;
            input.placeholder = "All values or type an exact value";
            label.appendChild(input);
        } else {
            const select = document.createElement("select");
            select.dataset.column = column.name;
            const all = document.createElement("option");
            all.value = "";
            all.textContent = "All values";
            select.appendChild(all);
            column.values.forEach(function (value) {
                const option = document.createElement("option");
                option.value = value;
                option.textContent = value;
                select.appendChild(option);
            });
            label.appendChild(select);
        }

        columnSlicers.appendChild(label);
    });
}

function renderSuggestions(suggestions) {
    analysisSuggestions.innerHTML = "";
    if (!suggestions || suggestions.length === 0) {
        return;
    }

    const heading = document.createElement("h3");
    heading.textContent = "Suggested analysis for your file";
    analysisSuggestions.appendChild(heading);

    suggestions.forEach(function (suggestion) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "suggestion-button";
        button.textContent = suggestion.label;
        button.addEventListener("click", function () {
            dashboardCommand.value = suggestion.label;
            dashboardChartType.value = suggestion.chart_type;
            dashboardAggregation.value = suggestion.aggregation || "sum";
            if (suggestion.dimension) {
                dashboardDimension.value = suggestion.dimension;
            }
            if (suggestion.left_column && suggestion.right_column) {
                useFormula.checked = true;
                formulaLeft.value = suggestion.left_column;
                formulaRight.value = suggestion.right_column;
                formulaOperator.value = suggestion.operator;
            } else {
                useFormula.checked = false;
                if (suggestion.metric && dashboardMetric.querySelector(
                    `option[value="${CSS.escape(suggestion.metric)}"]`
                )) {
                    dashboardMetric.value = suggestion.metric;
                }
            }
        });
        analysisSuggestions.appendChild(button);
    });
}

function collectSlicerFilters() {
    const filters = {};
    columnSlicers.querySelectorAll("select[data-column], input[type='text'][data-column]")
        .forEach(function (select) {
        if (select.value) {
            filters[select.dataset.column] = select.value;
        }
    });

    columnSlicers.querySelectorAll("input[data-column]").forEach(function (input) {
        const column = input.dataset.column;
        filters[column] = filters[column] || {};
        filters[column][input.dataset.bound] = input.value;
        if (filters[column].minimum === "" && filters[column].maximum === "") {
            delete filters[column];
        }
    });
    return filters;
}

async function buildDashboard() {
    buildDashboardButton.disabled = true;
    const command = dashboardCommand.value.trim();

    try {
        const response = await fetch("/api/build-dashboard", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                command,
                metric: dashboardMetric.value,
                dimension: dashboardDimension.value || null,
                chart_type: dashboardChartType.value,
                aggregation: dashboardAggregation.value,
                filters: collectSlicerFilters(),
                left_column: useFormula.checked ? formulaLeft.value : null,
                right_column: useFormula.checked ? formulaRight.value : null,
                operator: useFormula.checked ? formulaOperator.value : null
            })
        });
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Dashboard creation failed");
        }

        if (dynamicChart) {
            dynamicChart.destroy();
        }

        dynamicChart = new Chart(dynamicCanvas, {
            type: data.chart_type,
            data: {
                labels: data.labels,
                datasets: [{
                    label: data.metric ? data.metric.replace(/_/g, " ") : "Value",
                    data: data.values,
                    borderWidth: 2,
                    tension: 0.3,
                    fill: data.chart_type === "line"
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: true
                    }
                },
                scales: data.chart_type === "pie" || data.chart_type === "doughnut"
                    ? {}
                    : {
                        y: {
                            beginAtZero: true
                        }
                    }
            }
        });

        uploadStatus.textContent =
            `Dashboard built: ${data.title}. ${data.rows} rows analyzed.`;
    } catch (error) {
        uploadStatus.textContent = error.message;
    } finally {
        buildDashboardButton.disabled = false;
    }
}

if (buildDashboardButton) {
    buildDashboardButton.addEventListener("click", buildDashboard);
}

[
    formulaLeft,
    formulaRight,
    formulaOperator,
    useFormula,
    dashboardMetric,
    dashboardDimension,
    dashboardChartType,
    dashboardAggregation,
    columnSlicers
].forEach(function (control) {
    if (control) {
        control.addEventListener("change", function () {
            if (uploadedAnalysis) {
                buildDashboard();
            }
        });
    }
});
