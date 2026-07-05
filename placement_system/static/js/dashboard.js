function loadAnalytics(url) {
    fetch(url)
        .then((r) => r.json())
        .then((data) => {
            const ctxPlaced = document.getElementById("chartPlaced");
            const ctxBranch = document.getElementById("chartBranch");
            const ctxCompany = document.getElementById("chartCompany");
            const ctxPackages = document.getElementById("chartPackages");
            if (ctxPlaced) {
                new Chart(ctxPlaced, {
                    type: "pie",
                    data: {
                        labels: ["Placed", "Unplaced"],
                        datasets: [
                            {
                                data: [
                                    data.placed_vs_unplaced.placed,
                                    data.placed_vs_unplaced.unplaced,
                                ],
                                backgroundColor: ["#198754", "#ffc107"],
                            },
                        ],
                    },
                });
            }
            if (ctxBranch) {
                new Chart(ctxBranch, {
                    type: "bar",
                    data: {
                        labels: data.branch.map((b) => b.label),
                        datasets: [
                            {
                                label: "Students",
                                data: data.branch.map((b) => b.value),
                                backgroundColor: "#0d6efd",
                            },
                        ],
                    },
                });
            }
            if (ctxCompany) {
                new Chart(ctxCompany, {
                    type: "bar",
                    data: {
                        labels: data.company.map((c) => c.label),
                        datasets: [
                            {
                                label: "Job Posts",
                                data: data.company.map((c) => c.value),
                                backgroundColor: "#6610f2",
                            },
                        ],
                    },
                    options: {
                        plugins: { legend: { display: false } },
                    },
                });
            }
            if (ctxPackages && data.packages) {
                new Chart(ctxPackages, {
                    type: "bar",
                    data: {
                        labels: data.packages.map((p) => p.label),
                        datasets: [
                            {
                                label: "Offers",
                                data: data.packages.map((p) => p.value),
                                backgroundColor: "#20c997",
                            },
                        ],
                    },
                    options: {
                        plugins: { legend: { display: false } },
                    },
                });
            }
        })
        .catch((err) => console.error("Analytics fetch failed", err));
}

